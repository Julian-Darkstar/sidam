idf_component_register(SRCS "sidam.c" "sidam_ble.c" "sidam_prealert.c" "sidam_detector.c" "sidam_replay.c" INCLUDE_DIRS "." REQUIRES esp_driver_i2c esp_timer bt nvs_flash)
