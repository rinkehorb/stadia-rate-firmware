// Stock USB config descriptors live in the production flash (read-only) and are
// referenced by address instead of embedding 571 B of copies in our payload.
// Verified byte-identical to the PVT 337784 image at:
//   80  B @ 0x6011E45A, 204 B @ 0x6011E4D2, 287 B @ 0x6011E59E.
// HID EP 0x83 bInterval @72, EP 0x03 bInterval @79 on all three tables.
#pragma once
#include <stdint.h>

#define STOCK_CONFIG_80_ADDR   0x6011E45Au
#define STOCK_CONFIG_80_LEN    80
#define STOCK_CONFIG_204_ADDR  0x6011E4D2u
#define STOCK_CONFIG_204_LEN   204
#define STOCK_CONFIG_287_ADDR  0x6011E59Eu
#define STOCK_CONFIG_287_LEN   287
