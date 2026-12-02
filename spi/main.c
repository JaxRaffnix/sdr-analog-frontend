/*
 * Copyright 2017, 2026 NXP
 * All rights reserved.
 *
 * SPDX-License-Identifier: BSD-3-Clause
 */

#include "fsl_device_registers.h"
#include "fsl_debug_console.h"
#include "fsl_lpspi.h"
#include "board.h"
#include "app.h"

/*******************************************************************************
 * Definitions
 ******************************************************************************/
#define TRANSFER_BAUDRATE 500000U /*! Transfer baudrate - 500k */

/*******************************************************************************
 * Variables
 ******************************************************************************/
typedef struct
{
    uint8_t address;
    uint32_t value;
} adf4351_register_t;

static const adf4351_register_t adf4351InitSequence[] = {
    {5U, 0x00580005U},
    {4U, 0x009D0034U},
    {3U, 0x008004B3U},
    {2U, 0x00004E42U},
    {1U, 0x08008069U},
    {0U, 0x00398028U},
};

/*******************************************************************************
 * Prototypes
 ******************************************************************************/
static status_t ADF4351_WriteRegister(uint32_t value);

/*******************************************************************************
 * Code
 ******************************************************************************/
static status_t ADF4351_WriteRegister(uint32_t value)
{
    uint8_t txData[4];
    lpspi_transfer_t transfer;

    txData[0] = (uint8_t)(value >> 24U);
    txData[1] = (uint8_t)(value >> 16U);
    txData[2] = (uint8_t)(value >> 8U);
    txData[3] = (uint8_t)value;

    transfer.txData      = txData;
    transfer.rxData      = NULL;
    transfer.dataSize    = (uint32_t)sizeof(txData);
    transfer.configFlags = EXAMPLE_LPSPI_MASTER_PCS_FOR_TRANSFER;

    return LPSPI_MasterTransferBlocking(EXAMPLE_LPSPI_MASTER_BASEADDR, &transfer);
}

int main(void)
{
    BOARD_InitHardware();

    PRINTF("MCUX SDK version: %s\r\n", MCUXSDK_VERSION_FULL_STR);
    uint32_t srcClock_Hz;
    uint32_t i;
    lpspi_master_config_t masterConfig;
    status_t status;

    LPSPI_MasterGetDefaultConfig(&masterConfig);
    masterConfig.baudRate = TRANSFER_BAUDRATE;
    masterConfig.bitsPerFrame = 8U;
    masterConfig.cpol = kLPSPI_ClockPolarityActiveHigh;
    masterConfig.cpha = kLPSPI_ClockPhaseFirstEdge;
    masterConfig.direction = kLPSPI_MsbFirst;
    masterConfig.whichPcs = EXAMPLE_LPSPI_MASTER_PCS_FOR_INIT;
    masterConfig.pcsActiveHighOrLow = kLPSPI_PcsActiveLow;
    masterConfig.pcsToSckDelayInNanoSec        = 1000000000U / (masterConfig.baudRate * 2U);
    masterConfig.lastSckToPcsDelayInNanoSec    = 1000000000U / (masterConfig.baudRate * 2U);
    masterConfig.betweenTransferDelayInNanoSec = 1000000000U / (masterConfig.baudRate * 2U);

    srcClock_Hz = LPSPI_MASTER_CLK_FREQ;
    LPSPI_MasterInit(EXAMPLE_LPSPI_MASTER_BASEADDR, &masterConfig, srcClock_Hz);

    PRINTF("Programming ADF4351 for 1.500 GHz (26 MHz REFIN).\r\n");
    PRINTF("Assumes PCS0 drives LE, positive phase-detector polarity, 2.5 mA charge pump, and +2 dBm RF output.\r\n");

    for (i = 0U; i < (uint32_t)(sizeof(adf4351InitSequence) / sizeof(adf4351InitSequence[0])); i++)
    {
        status = ADF4351_WriteRegister(adf4351InitSequence[i].value);
        if (status != kStatus_Success)
        {
            PRINTF("ADF4351 write failed for R%u (status %d).\r\n",
                   (unsigned int)adf4351InitSequence[i].address, (int)status);
            while (1)
            {
            }
        }

        PRINTF("ADF4351 R%u <= 0x%08lX\r\n",
               (unsigned int)adf4351InitSequence[i].address, (unsigned long)adf4351InitSequence[i].value);
    }

    PRINTF("Register writes completed; PLL lock is not verified by this example.\r\n");
    while (1)
    {
    }
}
