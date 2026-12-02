`timescale 1ns/1ps
module tb;
  reg clk=0, Reset=0, Enable=1, LWI=0, LWD=0, EXF=0, WBF=0;
  reg [31:0] LAI=0, LDI=0, LAD=0, LDD=0;
  top uut(.clk(clk), .Reset(Reset), .Enable(Enable), .LoadWrite_IM(LWI), .LoadAddress_IM(LAI), .LoadData_IM(LDI),
          .LoadWrite_DM(LWD), .LoadAddress_DM(LAD), .LoadData_DM(LDD), .EX_MEM_Flush(EXF), .MEM_WB_Flush(WBF));
  integer n, i, fd; reg [31:0] H;
  integer c_fwd_exmem=0, c_fwd_memwb=0, c_stall=0, c_flush=0;
  always @(posedge clk) begin
    if (uut.u_ForwardingUnit_32.ForwardA==2'b10 || uut.u_ForwardingUnit_32.ForwardB==2'b10) c_fwd_exmem=c_fwd_exmem+1;
    if (uut.u_ForwardingUnit_32.ForwardA==2'b01 || uut.u_ForwardingUnit_32.ForwardB==2'b01) c_fwd_memwb=c_fwd_memwb+1;
    if (!uut.u_HazardDetectionUnit_32.PCWrite) c_stall=c_stall+1;
    if (uut.u_BranchJumpUnit_32.TakeBranch && uut.u_ID_EX_Register.PC_out != H) c_flush=c_flush+1;
  end
  task tick; begin #5 clk=1; #5 clk=0; end endtask
  initial begin
    if (!$value$plusargs("N=%d", n)) n = 100;
    if (!$value$plusargs("H=%h", H)) H = 32'hFFFFFFFF;
    #1 Reset=1; #2 Reset=0;
    repeat (n) tick;
    fd=$fopen("state.txt","w");
    for (i=0;i<32;i=i+1) $fdisplay(fd,"x%0d %08x", i, uut.u_RegisterFile_32.registers[i]);
    for (i=0;i<256;i=i+1) $fdisplay(fd,"m%0d %08x", i, uut.u_DataMemory_32.memory[i]);
    $fdisplay(fd,"pc %08x", uut.u_ProgramCounter_32.PC);
    $fdisplay(fd,"cov %0d %0d %0d %0d", c_fwd_exmem, c_fwd_memwb, c_stall, c_flush);
    $fclose(fd); $finish;
  end
endmodule
