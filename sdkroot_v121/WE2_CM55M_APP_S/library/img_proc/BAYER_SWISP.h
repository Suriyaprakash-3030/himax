#include <stdint.h>


void ApplySimpleToneMapping(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t blcEn, uint8_t gammaEn);

// Demosaic
void ApplyTFBPI(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t* yuvBuffer);

// CSC
//void YUVToRGB(uint8_t y, uint8_t u, uint8_t v, uint8_t* r, uint8_t* g, uint8_t* b, bool computeUV, int32_t* uvSum);
//void RGBToYUV(uint8_t r, uint8_t g, uint8_t b, uint8_t* y, uint8_t* u, uint8_t* v, bool computeUV);

/* SWISP Pipeline */

// Bayer raw data
void ApplySWISP_Bayer(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight);



void ApplySWISP_Bayer_helium(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight);
void ApplyTFBPI_helium(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight, uint8_t* yuvBuffer);

void apply_gamma_helium(uint8_t* rawBuffer, uint16_t imgWidth, uint16_t imgHeight);

