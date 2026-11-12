`timescale 1ns/1ps
module tb;
  reg clk=0, Reset=0, Enable=1, LWI=0, LWD=0, EXF=0, WBF=0;
  reg [31:0] LAI=0, LDI=0, LAD=0, LDD=0;
  top uut(.clk(clk), .Reset(Reset), .Enable(Enable), .LoadWrite_IM(LWI), .LoadAddress_IM(LAI), .LoadData_IM(LDI),
          .LoadWrite_DM(LWD), .LoadAddress_DM(LAD), .LoadData_DM(LDD), .EX_MEM_Flush(EXF), .MEM_WB_Flush(WBF));
  integer n, i, fd, act, seed, pc_hold, ok;
  reg [31:0] snap_pc; reg [31:0] snap_x [0:31];
  task tick; begin #5 clk=1; #5 clk=0; end endtask
  initial begin
    if (!$value$plusargs("N=%d", n)) n = 100;
    if (!$value$plusargs("S=%d", seed)) seed = 1;
    ok=1;
    #1 Reset=1; #2 Reset=0;
    act=0;
    while (act<n) begin
      if (($random(seed) & 3) == 0) begin
        Enable=0; #1;
        snap_pc = uut.u_ProgramCounter_32.PC;
        for (i=0;i<32;i=i+1) snap_x[i]=uut.u_RegisterFile_32.registers[i];
        repeat (1 + ($random(seed)&3)) tick;
        if (snap_pc !== uut.u_ProgramCounter_32.PC) ok=0;
        for (i=0;i<32;i=i+1) if (snap_x[i] !== uut.u_RegisterFile_32.registers[i]) ok=0;
        Enable=1; #1;
      end
      tick; act=act+1;
    end
    fd=$fopen("state.txt","w");
    for (i=0;i<32;i=i+1) $fdisplay(fd,"x%0d %08x", i, uut.u_RegisterFile_32.registers[i]);
    for (i=0;i<256;i=i+1) $fdisplay(fd,"m%0d %08x", i, uut.u_DataMemory_32.memory[i]);
    $fdisplay(fd,"pc %08x", uut.u_ProgramCounter_32.PC);
    $fdisplay(fd,"hold %0d", ok);
    $fclose(fd); $finish;
  end
endmodule
