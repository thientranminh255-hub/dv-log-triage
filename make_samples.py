import json
from pathlib import Path

Path("logs").mkdir(exist_ok=True)

SAMPLES = {
"uart_baud_mismatch.log": ("baud_rate_mismatch", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_basic_test
UVM_INFO @ 100ns: env.drv [DRV] Send byte 0x55 baud=115200
UVM_INFO @ 8700ns: env.mon [MON] Sample byte 0x55 baud=9600
UVM_ERROR @ 8700ns: env.sb [SB] Mismatch: exp=0x55 got=0xAA
UVM_INFO @ 9000ns: uvm_test_top [TEST] Test finished
"""),
"axi_wrong_addr.log": ("address_decode_error", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start axi_lite_rw_test
UVM_INFO @ 200ns: env.drv [DRV] WRITE addr=0x0000_0008 data=0xDEADBEEF
UVM_INFO @ 400ns: env.drv [DRV] READ addr=0x0000_0008
UVM_ERROR @ 450ns: env.sb [SB] Mismatch: exp=0xDEADBEEF got=0x00000000 addr=0x0000_000C
UVM_ERROR @ 450ns: env.sb [SB] Read from wrong register offset
"""),
"axi_handshake_timeout.log": ("handshake_timeout", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start axi_lite_wr_test
UVM_INFO @ 300ns: env.drv [DRV] AWVALID=1 WVALID=1
UVM_ERROR @ 5300ns: env.drv [DRV] Timeout waiting for AWREADY
UVM_FATAL @ 5300ns: uvm_test_top [TEST] Simulation aborted: handshake deadlock
"""),
"sva_fifo_overflow.log": ("fifo_overflow", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_burst_test
Error: Assertion a_no_overflow failed at 1200ns: tx_fifo wr_en while full
UVM_ERROR @ 1200ns: env.sb [SB] Dropped byte, fifo_full=1 count=16
"""),
"clean_pass.log": ("no_error", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_basic_test
UVM_INFO @ 9000ns: env.sb [SB] All 32 bytes matched
UVM_INFO @ 9000ns: uvm_test_top [TEST] TEST PASSED
"""),
}

labels = {}
for name, (label, text) in SAMPLES.items():
    Path("logs", name).write_text(text)
    labels[name] = label
Path("labels.json").write_text(json.dumps(labels, indent=2))
print(f"Đã tạo {len(SAMPLES)} file log và labels.json")