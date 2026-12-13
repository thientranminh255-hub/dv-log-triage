import json
from pathlib import Path

Path("logs_heldout").mkdir(exist_ok=True)

SAMPLES = {
"read_channel_stall.log": ("handshake_timeout", """\
UVM_INFO @ 150ns: env.drv [DRV] READ addr=0x08 ARVALID=1
UVM_ERROR @ 4150ns: env.drv [DRV] ARREADY not asserted within 4000ns
UVM_FATAL @ 4150ns: uvm_test_top [TEST] Read channel stalled, aborting
"""),
"decerr_on_unmapped.log": ("address_decode_error", """\
UVM_INFO @ 300ns: env.drv [DRV] READ addr=0x0000_0100
UVM_ERROR @ 360ns: env.mon [MON] RRESP=DECERR, expected OKAY for addr=0x0000_0100
UVM_ERROR @ 360ns: env.sb [SB] Address 0x100 is not decoded by any slave register
"""),
"divisor_wrong.log": ("baud_rate_mismatch", """\
UVM_INFO @ 50ns: env.cfg [CFG] clk=50MHz, divisor=434 (target 115200)
UVM_INFO @ 60ns: env.rx_cfg [CFG] clk=50MHz, divisor=5208 (target 9600)
UVM_ERROR @ 2500ns: env.sb [SB] Frame error on received byte, bit timing off
UVM_ERROR @ 3500ns: env.sb [SB] Data mismatch: exp=0x3C got=0x78
"""),
"tx_queue_full.log": ("fifo_overflow", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start uart_stress_test
UVM_WARNING @ 1800ns: env.drv [DRV] tx_fifo level=15/16
Error: Assertion p_fifo_not_full_on_push failed at 1850ns
UVM_ERROR @ 1850ns: env.sb [SB] Push rejected, 3 bytes lost
"""),
"parity_fail.log": ("other", """\
UVM_INFO @ 100ns: env.drv [DRV] Send 0x7F parity=even
UVM_ERROR @ 900ns: env.mon [MON] Parity error on received frame
UVM_ERROR @ 900ns: env.sb [SB] Mismatch in parity bit: exp=1 got=0
"""),
"warnings_only_pass.log": ("no_error", """\
UVM_INFO @ 0: uvm_test_top [TEST] Start axi_lite_rw_test
UVM_WARNING @ 20ns: env [CFG] Seed not specified, using default
UVM_WARNING @ 7000ns: env.cov [COV] Functional coverage 78%
UVM_INFO @ 8000ns: env.sb [SB] 24/24 transactions matched
UVM_INFO @ 8000ns: uvm_test_top [TEST] TEST PASSED
"""),
}

labels = {}
for name, (label, text) in SAMPLES.items():
    Path("logs_heldout", name).write_text(text)
    labels[name] = label
Path("labels_heldout.json").write_text(json.dumps(labels, indent=2))
print(f"Created {len(SAMPLES)} held-out logs")