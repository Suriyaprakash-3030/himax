//#define RGBIR_SWISP
#if defined(RGBIR_SWISP)

#ifdef __cplusplus
extern "C"
{
#endif

#pragma once

#include <stdint.h>

// Parameter (BLC)
const uint8_t BL = 8;			        // Depend on sensor black level (u8.0)
const uint16_t DRE_GAIN = 264;	        // u1.8 (= Round((255 / (255 - BL)) * 256))

// Parameter (IR Subtraction) (Should enable BLC)
const uint16_t BLC_IR_SUBTRACT = 0;     // Determine how much IR component to remove (0 - 0%, 256 - 100%) (u1.8)
const uint8_t BLC_MAX_OFFSET = 128;     // Maximum offset (BL + IR) for subtraction (To avoid artifact at highlight) (u8.0)

// Parameters (AWB)
const uint8_t AWB_STAT_YLMT_MIN = 8;
const uint8_t AWB_STAT_YLMT_MAX = 216;
const uint16_t AWB_STAT_YLMT_TH = 100;
const uint16_t AWB_GAIN_SFT = 8;

const uint16_t AWB_SUBSAMPLE = 2;       // Step size for AWB statistics
const uint16_t AWB_GAIN_MIN = 256;      // Min. channel gain (u4.8)
const uint16_t AWB_GAIN_MAX = 1024;     // Max. channel gain (u4.8)

// Parameter (CCM)
// Default CCM : 202307 update for 海帶V1 (May need calibration for different sensor) (s2.8)
const int8_t CCM_WEIGHT = 0;	        // Adjust color saturation. Range: -16 ~ 127 (-1x ~ 7.9375x) (s3.4)
const int32_t CCM_DEFAULT[9] = { 296,  10,  -50,
                                 -38, 335,  -41,
                                  -9,  -32, 297 };

// Parameter (Gamma) (1/2.2)
const uint8_t _rgbir_LUT_GAMMA_TABLE[256] = {
      0,  20,  28,  33,  38,  42,  46,  49,  52,  55,  58,  61,  63,  65,  68,  70,
     72,  74,  76,  78,  80,  81,  83,  85,  87,  88,  90,  91,  93,  94,  96,  97,
     99, 100, 102, 103, 104, 106, 107, 108, 109, 111, 112, 113, 114, 115, 117, 118,
    119, 120, 121, 122, 123, 124, 125, 126, 128, 129, 130, 131, 132, 133, 134, 135,
    136, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 147, 148, 149,
    150, 151, 152, 153, 153, 154, 155, 156, 157, 158, 158, 159, 160, 161, 162, 162,
    163, 164, 165, 165, 166, 167, 168, 168, 169, 170, 171, 171, 172, 173, 174, 174,
    175, 176, 176, 177, 178, 178, 179, 180, 181, 181, 182, 183, 183, 184, 185, 185,
    186, 187, 187, 188, 189, 189, 190, 190, 191, 192, 192, 193, 194, 194, 195, 196,
    196, 197, 197, 198, 199, 199, 200, 200, 201, 202, 202, 203, 203, 204, 205, 205,
    206, 206, 207, 208, 208, 209, 209, 210, 210, 211, 212, 212, 213, 213, 214, 214,
    215, 216, 216, 217, 217, 218, 218, 219, 219, 220, 220, 221, 222, 222, 223, 223,
    224, 224, 225, 225, 226, 226, 227, 227, 228, 228, 229, 229, 230, 230, 231, 231,
    232, 232, 233, 233, 234, 234, 235, 235, 236, 236, 237, 237, 238, 238, 239, 239,
    240, 240, 241, 241, 242, 242, 243, 243, 244, 244, 245, 245, 246, 246, 247, 247,
    248, 248, 249, 249, 249, 250, 250, 251, 251, 252, 252, 253, 253, 254, 254, 255 };

/* SWISP Function Block */

// Binning / Subsample
void ApplySubsample(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t x0, uint8_t y0, uint8_t step, uint8_t* monoBuffer);

/* SWISP Pipeline */

// 4x4 RGBIR raw data
// Support only the below patterns
// (1)    B  G  R  G    (2)    R  G  B  G
//        G IR  G IR           G IR  G IR
//        R  G  B  G           B  G  R  G
//        G IR  G IR           G IR  G IR
void ApplySWISP_RGBIR2RGB(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t firstR, uint8_t* rgbBuffer, uint8_t* irBuffer);

void AWB_bgrir_bin2_blc_gain_ccm_gamma_helium(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t firstR, uint8_t* rgbBuffer, uint8_t* irBuffer);

#ifdef __cplusplus
}
#endif

#endif
