import json
from pathlib import Path

Path("logs").mkdir(exist_ok=True)

long_fifo = "UVM_INFO @ 0: uvm_test_top [TEST] Start uart_burst_test\n"
for i in range(40):
    long_fifo += f"UVM_INFO @ {100 + i*50}ns: env.drv [DRV] Send byte 0x{i:02X}\n"
long_fifo += (
    "Error: Assertion a_no_overflow failed at 2300ns: tx_fifo wr_en while full\n"
    "UVM_ERROR @ 2300ns: env.sb [SB] Dropped byte 0x2A, fifo_full=1\n"
)

SAMPLES = {
"noisy_pass.log": ("no_error", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_basic_test
UVM_WARNING @ 10ns: env [CFG] Using deprecated config API
UVM_WARNING @ 500ns: env.cov [COV] Coverage below target: 82% < 90%
UVM_INFO @ 9000ns: env.sb [SB] All 32 bytes matched
UVM_INFO @ 9000ns: uvm_test_top [TEST] TEST PASSED
"""),
"uart_cascade_baud.log": ("baud_rate_mismatch", """\
UVM_INFO @ 100ns: env.drv [DRV] Config baud=115200
UVM_INFO @ 100ns: env.mon [MON] Config baud=57600
UVM_ERROR @ 3000ns: env.sb [SB] Mismatch byte 0: exp=0x41 got=0x82
UVM_ERROR @ 4000ns: env.sb [SB] Mismatch byte 1: exp=0x42 got=0x84
UVM_ERROR @ 5000ns: env.sb [SB] Mismatch byte 2: exp=0x43 got=0x86
UVM_FATAL @ 5000ns: uvm_test_top [TEST] Too many scoreboard errors
"""),
"axi_timeout_then_mismatch.log": ("handshake_timeout", """\
UVM_INFO @ 200ns: env.drv [DRV] WRITE addr=0x04 data=0x1234 AWVALID=1 WVALID=1
UVM_ERROR @ 5200ns: env.drv [DRV] Timeout waiting for WREADY
UVM_INFO @ 5300ns: env.drv [DRV] READ addr=0x04
UVM_ERROR @ 5400ns: env.sb [SB] Mismatch: exp=0x1234 got=0x0000
"""),
"axi_outside_map.log": ("address_decode_error", """\
UVM_INFO @ 200ns: env.drv [DRV] WRITE addr=0x0000_0040 data=0xFF
UVM_ERROR @ 260ns: env.mon [MON] BRESP=SLVERR exp=OKAY addr=0x0000_0040
UVM_ERROR @ 260ns: env.sb [SB] Access outside register map (valid range 0x00-0x1C)
"""),
"long_fifo_overflow.log": ("fifo_overflow", long_fifo),
"x_after_reset.log": ("other", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_basic_test
UVM_ERROR @ 40ns: env.mon [MON] tx_data contains X after reset release
UVM_ERROR @ 40ns: env.sb [SB] Unknown value on txd, rst_n deasserted at 30ns
"""),
"clk_enable_stuck.log": ("other", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start axi_lite_rw_test
UVM_ERROR @ 2000ns: env.sb [SB] No response from DUT, clk_en stuck low
UVM_FATAL @ 2000ns: uvm_test_top [TEST] DUT idle, clock gating never released
"""),
"compile_error.log": ("other", """\
Error-[SE] Syntax error
  Following verilog source has syntax error :
  "uart_tx.sv", 57: token is ';'
  Expecting 'endcase' before ';'
1 error
CPU time: 0.2 seconds to compile
"""),
}

labels_path = Path("labels.json")
labels = json.loads(labels_path.read_text()) if labels_path.exists() else {}
for name, (label, text) in SAMPLES.items():
    Path("logs", name).write_text(text)
    labels[name] = label
labels_path.write_text(json.dumps(labels, indent=2))
print(f"Đã thêm {len(SAMPLES)} log khó, tổng cộng {len(labels)} log trong labels.json")