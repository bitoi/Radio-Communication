#include "main.h"
#include "fir_coefficients.h"

#include <stdint.h>
#include <string.h>

#define FIR_FRAME_HEADER_SIZE 7U
#define FIR_FRAME_MAX_SAMPLES 64U
#define FIR_MAX_REQUEST_SIZE  (FIR_FRAME_HEADER_SIZE + (2U * FIR_FRAME_MAX_SAMPLES))
#define FIR_MAX_RESPONSE_SIZE (FIR_FRAME_HEADER_SIZE + (4U * FIR_FRAME_MAX_SAMPLES))
#define FIR_SCALE             10000.0f

static const uint8_t reqMagic[4] = { 'F', 'I', 'R', '1' };
static const uint8_t rspMagic[4] = { 'O', 'U', 'T', '1' };

static uint8_t requestBuffer[FIR_MAX_REQUEST_SIZE];
static uint32_t requestIndex = 0U;
static uint32_t requestLength = 0U;
static uint8_t responseBuffer[FIR_MAX_RESPONSE_SIZE + 4U];

static float firHistory[FIR_NUM_TAPS] = { 0.0f };
static uint32_t firWriteIndex = 0U;

void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_USART1_UART_Init(void);
static void UART1_SendBuffer(const uint8_t *buf, uint32_t len);
static float FIR_ProcessSample(uint16_t adcCode);
static void FIR_ProcessAndReplyFrame(void);
static void FIR_FeedByte(uint8_t value);

int main(void)
{
  SCB->VTOR = 0x08000000U;

  HAL_Init();
  HAL_RCC_DeInit();
  SystemClock_Config();
  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0U;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
  __DSB();
  __ISB();

  MX_GPIO_Init();
  MX_USART1_UART_Init();

  /* Blink PC13 twice (active-low on Black Pill) to signal firmware boot. */
  for (uint32_t i = 0U; i < 2U; ++i)
  {
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET);
    HAL_Delay(60U);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);
    HAL_Delay(60U);
  }

  /* Flush any residual bytes/flags left on USART1 from bootloader transition. */
  while (USART1->SR & (USART_SR_RXNE | USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
  {
    (void)USART1->DR;
  }

  while (1)
  {
    uint32_t sr = USART1->SR;
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
    {
      uint8_t dummy = (uint8_t)(USART1->DR & 0xFFU);
      if (sr & USART_SR_RXNE)
      {
        FIR_FeedByte(dummy);
      }
      continue;
    }

    if (sr & USART_SR_RXNE)
    {
      uint8_t byte = (uint8_t)(USART1->DR & 0xFFU);
      FIR_FeedByte(byte);
    }
  }
}

static void FIR_ResetParser(void)
{
  requestIndex = 0U;
  requestLength = 0U;
}

static float FIR_ProcessSample(uint16_t adcCode)
{
  float voltage;
  float input;
  float output = 0.0f;
  uint32_t k;

  if (adcCode > FIR_ADC_MAX_CODE)
  {
    adcCode = FIR_ADC_MAX_CODE;
  }

  voltage = ((float)adcCode * FIR_ADC_VREF_V) / (float)FIR_ADC_MAX_CODE;
  input = (voltage - FIR_ADC_MID_V) / FIR_VOLTS_PER_SIGNAL_UNIT;

  firHistory[firWriteIndex] = input;
  for (k = 0U; k < FIR_NUM_TAPS; ++k)
  {
    uint32_t historyIndex = (firWriteIndex + FIR_NUM_TAPS - k) % FIR_NUM_TAPS;
    output += fir_coefficients[k] * firHistory[historyIndex];
  }

  firWriteIndex = (firWriteIndex + 1U) % FIR_NUM_TAPS;
  return output;
}

static void FIR_ProcessAndReplyFrame(void)
{
  uint16_t sequence = (uint16_t)requestBuffer[4] |
                      ((uint16_t)requestBuffer[5] << 8);
  uint8_t count = requestBuffer[6];
  uint32_t i;
  uint32_t outIndex = FIR_FRAME_HEADER_SIZE;

  if (sequence == 0U)
  {
    memset(firHistory, 0, sizeof(firHistory));
    firWriteIndex = 0U;
  }

  responseBuffer[0] = rspMagic[0];
  responseBuffer[1] = rspMagic[1];
  responseBuffer[2] = rspMagic[2];
  responseBuffer[3] = rspMagic[3];
  responseBuffer[4] = (uint8_t)(sequence & 0xFFU);
  responseBuffer[5] = (uint8_t)(sequence >> 8);
  responseBuffer[6] = count;

  uint32_t t0 = DWT->CYCCNT;
  for (i = 0U; i < count; ++i)
  {
    uint32_t sampleIndex = FIR_FRAME_HEADER_SIZE + (2U * i);
    uint16_t adcCode = (uint16_t)requestBuffer[sampleIndex] |
                       ((uint16_t)requestBuffer[sampleIndex + 1U] << 8);
    float filtered = FIR_ProcessSample(adcCode);
    float scaledFloat = filtered * FIR_SCALE;
    int32_t scaled;

    if (scaledFloat >= 0.0f)
    {
      scaled = (int32_t)(scaledFloat + 0.5f);
    }
    else
    {
      scaled = (int32_t)(scaledFloat - 0.5f);
    }

    responseBuffer[outIndex++] = (uint8_t)((uint32_t)scaled & 0xFFU);
    responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 8) & 0xFFU);
    responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 16) & 0xFFU);
    responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 24) & 0xFFU);
  }

  uint32_t delta = DWT->CYCCNT - t0;
  for (uint32_t shift = 0U; shift < 32U; shift += 8U) {
    responseBuffer[outIndex++] = (uint8_t)(delta >> shift);
  }
  HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
  UART1_SendBuffer(responseBuffer, outIndex);
}

static void FIR_FeedByte(uint8_t value)
{
  if (requestIndex < 4U)
  {
    if (value == reqMagic[requestIndex])
    {
      requestBuffer[requestIndex++] = value;
    }
    else
    {
      requestIndex = (value == reqMagic[0]) ? 1U : 0U;
      if (requestIndex == 1U)
      {
        requestBuffer[0] = value;
      }
    }
    return;
  }

  if (requestIndex >= FIR_MAX_REQUEST_SIZE)
  {
    FIR_ResetParser();
    return;
  }

  requestBuffer[requestIndex++] = value;

  if (requestIndex == FIR_FRAME_HEADER_SIZE)
  {
    uint8_t count = requestBuffer[6];
    if ((count == 0U) || (count > FIR_FRAME_MAX_SAMPLES))
    {
      FIR_ResetParser();
      return;
    }
    requestLength = FIR_FRAME_HEADER_SIZE + (2U * (uint32_t)count);
  }

  if ((requestLength != 0U) && (requestIndex == requestLength))
  {
    FIR_ProcessAndReplyFrame();
    FIR_ResetParser();
  }
}

static void UART1_SendBuffer(const uint8_t *buf, uint32_t len)
{
  for (uint32_t i = 0U; i < len; ++i)
  {
    while ((USART1->SR & USART_SR_TXE) == 0U)
    {
    }
    USART1->DR = buf[i];
  }
  while ((USART1->SR & USART_SR_TC) == 0U)
  {
  }
}

void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  /* Prefer onboard 25 MHz HSE crystal for accurate 96 MHz SYSCLK / 115200 baud */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLM = 25;
  RCC_OscInitStruct.PLL.PLLN = 192;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = 4;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    /* Fallback to HSI 16 MHz if HSE crystal fails to start */
    RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
    RCC_OscInitStruct.HSIState = RCC_HSI_ON;
    RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
    RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
    RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSI;
    RCC_OscInitStruct.PLL.PLLM = 16;
    RCC_OscInitStruct.PLL.PLLN = 192;
    RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
    RCC_OscInitStruct.PLL.PLLQ = 4;
    if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
    {
      Error_Handler();
    }
  }

  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK |
                                RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_3) != HAL_OK)
  {
    Error_Handler();
  }
}

static void MX_GPIO_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};

  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOC_CLK_ENABLE();

  HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);
  GPIO_InitStruct.Pin = GPIO_PIN_13;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);
}

static void MX_USART1_UART_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};

  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_USART1_CLK_ENABLE();
  __HAL_RCC_USART1_FORCE_RESET();
  __HAL_RCC_USART1_RELEASE_RESET();

  /* PA9 = USART1_TX, PA10 = USART1_RX */
  GPIO_InitStruct.Pin = GPIO_PIN_9 | GPIO_PIN_10;
  GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
  GPIO_InitStruct.Pull = GPIO_PULLUP;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  GPIO_InitStruct.Alternate = GPIO_AF7_USART1;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

  /* APB2 = 96 MHz -> 96,000,000 / 115,200 = 833.33 -> BRR = 833 (8N2 TX for extra stop margin) */
  USART1->CR1 = 0U;
  USART1->CR2 = USART_CR2_STOP_1;
  USART1->CR3 = 0U;
  USART1->BRR = 833U;
  USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

void Error_Handler(void)
{
  __disable_irq();
  while (1)
  {
  }
}

/* Cortex-M4 core & SysTick handlers */
void NMI_Handler(void) { while (1) {} }
void HardFault_Handler(void) { while (1) {} }
void MemManage_Handler(void) { while (1) {} }
void BusFault_Handler(void) { while (1) {} }
void UsageFault_Handler(void) { while (1) {} }
void SVC_Handler(void) {}
void DebugMon_Handler(void) {}
void PendSV_Handler(void) {}
void SysTick_Handler(void) { HAL_IncTick(); }

