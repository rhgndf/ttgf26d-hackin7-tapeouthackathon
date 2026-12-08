`default_nettype none
`timescale 1ns / 1ps

/* This testbench just instantiates the module and makes some convenient wires
   that can be driven / tested by the cocotb test.py.
*/
module tb ();

  // Dump the signals to a FST file. You can view it with gtkwave or surfer.
  // By default the internals of the macros (hackin7_pll_dig RTL with the ckv clock,
  // hackin7_pll_analog model with the real-valued loop filter) are not dumped to keep
  // tb.fst small; use "make DUMP_ALL=1" to dump everything.
  initial begin
    $dumpfile("tb.fst");
`ifdef DUMP_ALL
    $dumpvars(0, tb);
`else
    $dumpvars(1, tb);
    $dumpvars(1, tb.user_project);
`endif
    #1;
  end

  // Wire up the inputs and outputs:
  reg clk;
  reg rst_n;
  reg ena;
  reg [7:0] ui_in;
  reg [7:0] uio_in;
  wire [7:0] uo_out;
  wire [7:0] uio_out;
  wire [7:0] uio_oe;
`ifdef GL_TEST
  wire VPWR = 1'b1;
  wire VGND = 1'b0;
`endif

  // I2C SDA open-drain bus model: the cocotb master drives uio_in[0] (1 = released),
  // the DUT pulls the line low when uio_oe[0] = 1 (uio_out[0] = 0).
  wire sda_line = uio_in[0] & ~(uio_oe[0] & ~uio_out[0]);

  // Named taps of the outputs for the cocotb test
  // (uo[2..4] = FB_MON / CK_MON / REF_MON with MULTI_OUT = 0, CH1..CH3 with MULTI_OUT = 1)
  wire ch0     = uo_out[0];
  wire lock    = uo_out[1];
  wire fb_mon  = uo_out[2];
  wire ck_mon  = uo_out[3];
  wire ref_mon = uo_out[4];
  wire ch1     = uo_out[2];
  wire ch2     = uo_out[3];
  wire ch3     = uo_out[4];

  // Replace tt_um_example with your module name:
  tt_um_hackin7_tapeouthackathon user_project (

      // Include power ports for the Gate Level test:
`ifdef GL_TEST
      .VPWR(VPWR),
      .VGND(VGND),
`endif

      .ui_in  (ui_in),    // Dedicated inputs
      .uo_out (uo_out),   // Dedicated outputs
      .uio_in ({uio_in[7:1], sda_line}),  // IOs: Input path (SDA via bus model)
      .uio_out(uio_out),  // IOs: Output path
      .uio_oe (uio_oe),   // IOs: Enable path (active high: 0=input, 1=output)
      .ena    (ena),      // enable - goes high when design is selected
      .clk    (clk),      // clock
      .rst_n  (rst_n)     // not reset
  );

endmodule
