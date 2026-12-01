`timescale 1ns/1ps
// Registra, ciclo a ciclo, o PC e os sinais de stall, flush e forwarding (para o diagrama do pipeline).
module tb;
  reg clk=0, Reset=0, Enable=1;
  top uut(.clk(clk), .Reset(Reset), .Enable(Enable), .LoadWrite_IM(1'b0), .LoadAddress_IM(32'b0), .LoadData_IM(32'b0),
          .LoadWrite_DM(1'b0), .LoadAddress_DM(32'b0), .LoadData_DM(32'b0), .EX_MEM_Flush(1'b0), .MEM_WB_Flush(1'b0));
  integer n, c, fd;
  initial begin
    if (!$value$plusargs("N=%d", n)) n = 14;
    #1 Reset=1; #2 Reset=0;
    fd=$fopen("trace.txt","w");
    for (c=0;c<n;c=c+1) begin
      #4 $fdisplay(fd,"%0d %h %0d %0d %h %0d %0d %0d", c, uut.u_ProgramCounter_32.PC, !uut.u_HazardDetectionUnit_32.PCWrite,
                   uut.u_BranchJumpUnit_32.TakeBranch, uut.u_ID_EX_Register.PC_out, uut.u_ID_EX_Register.opcode_out,
                   uut.u_ForwardingUnit_32.ForwardA, uut.u_ForwardingUnit_32.ForwardB);
      #1 clk=1; #5 clk=0;
    end
    $fclose(fd); $finish;
  end
endmodule
