// FORIOT / GOOUUU ESP32-S3-CAM V1.5. The second USB-C socket marked TTL is UART0.
#include <stdatomic.h>
#include "esp_camera.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "usb_device_uvc.h"

static const char *TAG = "lab_camera";
enum { TRANSFER_BYTES = CONFIG_CAMERA_JPEG_MODE_FRAME_SIZE };
typedef struct {
    int width, height, fps, jpeg_quality;
    framesize_t preset;
} camera_mode_t;

static const camera_mode_t modes[] = {
    {640, 480, 15, 12, FRAMESIZE_VGA},
    {1280, 720, 5, 14, FRAMESIZE_HD},
    {1920, 1080, 2, 18, FRAMESIZE_FHD},
    {2592, 1944, 1, 24, FRAMESIZE_QSXGA},
};
static atomic_int requested_mode;
static int active_mode;  // Owned by the single UVC frame producer.
static camera_fb_t *borrowed_frame;
static uvc_fb_t usb_frame;

static esp_err_t start_stream(uvc_format_t format, int width, int height, int rate, void *ctx)
{
    if (format == UVC_FORMAT_JPEG) {
        for (int i = 0; i < sizeof(modes) / sizeof(modes[0]); i++) {
            if (width == modes[i].width && height == modes[i].height && rate == modes[i].fps) {
                atomic_store(&requested_mode, i);
                return ESP_OK;
            }
        }
    }
    return ESP_ERR_NOT_SUPPORTED;
}

static int apply_mode(const camera_mode_t *mode)
{
    sensor_t *sensor = esp_camera_sensor_get();
    if (sensor->set_quality(sensor, mode->jpeg_quality) != 0 ||
        sensor->set_framesize(sensor, mode->preset) != 0) {
        return -1;
    }
    if (mode->width == 2592) {
        // The stock OV5640 QSXGA preset sets the JPEG clock but crops to 2560x1920.
        // Use the full DVP active window and processing margins from the Linux OV5640 driver.
        if (sensor->set_res_raw(sensor, 0, 0, 2623, 1951, 16, 4, 2844, 1968,
                                mode->width, mode->height, false, false) != 0) {
            return -1;
        }
    }
    return 0;
}

// The camera HAL labels queued frames with the current mode, even across a switch.
// Check the baseline JPEG's start-of-frame header to identify what was actually captured.
static bool jpeg_matches(const camera_fb_t *fb, const camera_mode_t *mode)
{
    const uint8_t *b = fb->buf;
    size_t n = fb->len;
    if (n < 4 || b[0] != 0xff || b[1] != 0xd8 || b[n-2] != 0xff || b[n-1] != 0xd9) {
        return false;
    }
    size_t i = 2;
    while (i + 4 <= n && b[i++] == 0xff) {
        while (i < n && b[i] == 0xff) {
            i++;
        }
        if (i + 3 > n) {
            return false;
        }
        const unsigned marker = b[i++];
        const size_t length = (b[i] << 8) | b[i + 1];
        if (length < 2 || length > n - i || marker == 0xda) {
            return false;
        }
        if (marker == 0xc0) {
            return length >= 8 && ((b[i+3] << 8) | b[i+4]) == mode->height &&
                   ((b[i+5] << 8) | b[i+6]) == mode->width;
        }
        i += length;
    }
    return false;
}

static uvc_fb_t *get_frame(void *ctx)
{
    const int wanted = atomic_load(&requested_mode);
    const camera_mode_t *mode = &modes[wanted];
    if (active_mode != wanted) {
        active_mode = -1;
        if (apply_mode(mode) != 0) {
            ESP_LOGE(TAG, "Sensor rejected %d x %d", mode->width, mode->height);
            return NULL;
        }
        active_mode = wanted;
    }
    borrowed_frame = esp_camera_fb_get();
    if (!borrowed_frame) {
        return NULL;
    }
    if (!jpeg_matches(borrowed_frame, mode)) {
        esp_camera_fb_return(borrowed_frame);
        borrowed_frame = NULL;
        return NULL;
    }
    // The full-speed isochronous endpoint has a 512-byte packet per millisecond.
    // Detailed scenes can exceed its per-frame budget. Tune the next JPEG at the sensor.
    sensor_t *sensor = esp_camera_sensor_get();
    if (borrowed_frame->len > 450000U / mode->fps && sensor->status.quality < 40) {
        int quality = sensor->status.quality + 3;
        sensor->set_quality(sensor, quality > 40 ? 40 : quality);
    }
    usb_frame = (uvc_fb_t) {
        .buf = borrowed_frame->buf, .len = borrowed_frame->len,
        .width = mode->width, .height = mode->height,
        .format = UVC_FORMAT_JPEG, .timestamp = borrowed_frame->timestamp,
    };
    return &usb_frame;
}

static void release_frame(uvc_fb_t *frame, void *ctx)
{
    esp_camera_fb_return(borrowed_frame);
    borrowed_frame = NULL;
}

static void stop_stream(void *ctx)
{
    ESP_LOGI(TAG, "Host closed stream");
}

void app_main(void)
{
    const camera_config_t camera = {
        .pin_pwdn = -1, .pin_reset = -1,
        .pin_sccb_sda = 4, .pin_sccb_scl = 5,
        .pin_vsync = 6, .pin_href = 7, .pin_xclk = 15, .pin_pclk = 13,
        .pin_d0 = 11, .pin_d1 = 9, .pin_d2 = 8, .pin_d3 = 10,
        .pin_d4 = 12, .pin_d5 = 18, .pin_d6 = 17, .pin_d7 = 16,
        .xclk_freq_hz = 20000000,
        .ledc_timer = LEDC_TIMER_0, .ledc_channel = LEDC_CHANNEL_0,
        .pixel_format = PIXFORMAT_JPEG, .frame_size = FRAMESIZE_VGA,
        .jpeg_quality = 12, .fb_count = 2,
        .fb_location = CAMERA_FB_IN_PSRAM, .grab_mode = CAMERA_GRAB_LATEST,
    };
    esp_err_t err = esp_camera_init(&camera);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Camera initialization failed: %s", esp_err_to_name(err));
        return;
    }
    // Exercise the camera bus even if only TTL is plugged in, before USB enumeration.
    camera_fb_t *sample = esp_camera_fb_get();
    if (!sample) {
        ESP_LOGE(TAG, "Sensor responded, but no frame arrived");
        return;
    }
    const bool valid = sample->format == PIXFORMAT_JPEG && sample->width == 640 &&
                       sample->height == 480 && sample->len >= 4 &&
                       sample->buf[0] == 0xff && sample->buf[1] == 0xd8 &&
                       sample->buf[sample->len - 2] == 0xff && sample->buf[sample->len - 1] == 0xd9;
    ESP_LOGI(TAG, "Sensor PID 0x%04x, first frame %ux%u, %u bytes, JPEG %s",
             (unsigned)esp_camera_sensor_get()->id.PID, (unsigned)sample->width,
             (unsigned)sample->height, (unsigned)sample->len, valid ? "OK" : "invalid");
    esp_camera_fb_return(sample);
    uint8_t *transfer = heap_caps_malloc(TRANSFER_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!transfer) {
        ESP_LOGE(TAG, "Failed to allocate USB transfer buffer");
        return;
    }
    uvc_device_config_t uvc = {
        .uvc_buffer = transfer, .uvc_buffer_size = TRANSFER_BYTES,
        .start_cb = start_stream, .fb_get_cb = get_frame,
        .fb_return_cb = release_frame, .stop_cb = stop_stream,
    };
    ESP_ERROR_CHECK(uvc_device_config(0, &uvc));
    ESP_ERROR_CHECK(uvc_device_init());
    ESP_LOGI(TAG, "Lab Desk Camera ready on OTG");
}
