`timescale 1ns/1ps
module tb;
  reg clk=0, Reset=0, Enable=1, LWI=0, LWD=0, EXF=0, WBF=0;
  reg [31:0] LAI=0, LDI=0, LAD=0, LDD=0;
  top uut(.clk(clk), .Reset(Reset), .Enable(Enable), .LoadWrite_IM(LWI), .LoadAddress_IM(LAI), .LoadData_IM(LDI),
          .LoadWrite_DM(LWD), .LoadAddress_DM(LAD), .LoadData_DM(LDD), .EX_MEM_Flush(EXF), .MEM_WB_Flush(WBF));
  task tick; begin #5 clk=1; #5 clk=0; end endtask
  reg [31:0] pc0;
  initial begin
    #1 Reset=1; #2 Reset=0;
    repeat(3) tick;
    Enable=0; pc0=uut.u_ProgramCounter_32.PC;
    // IM: substitui instrucao no endereco 0x14 por addi x4,x0,0x55
    LAI=32'h14; LDI=32'h05500213; #2 LWI=1; #2 LWI=0;
    // DM: grava 0x2A no endereco 8
    LAD=8; LDD=32'h2A; #2 LWD=1; #2 LWD=0;
    LDD=15; #2;
    $display("pausa: PC antes=%h depois=%h | IM[0x14]=%h | DM[8]=%h (dbg %h)", pc0, uut.u_ProgramCounter_32.PC,
       uut.u_InstructionMemory_32.memory[5], uut.u_DataMemory_32.memory[2], uut.u_DataMemory_32.DebugLoadData);
    // escrita com Enable=1 deve ser ignorada
    Enable=1; LAD=12; LDD=32'h99; #2 LWD=1; #2 LWD=0; $display("LoadWrite com Enable=1: DM[12]=%h (esperado 0)", uut.u_DataMemory_32.memory[3]);
    repeat(20) tick;
    $display("apos retomar: x3=%h (esperado 2a)  x4=%h (esperado 55)  x1=%h x2=%h", uut.u_RegisterFile_32.registers[3], uut.u_RegisterFile_32.registers[4], uut.u_RegisterFile_32.registers[1], uut.u_RegisterFile_32.registers[2]);
    #1 Reset=1; #2 Reset=0;
    $display("apos reset: PC=%h x3=%h DM[2]=%h IM[5]=%h", uut.u_ProgramCounter_32.PC, uut.u_RegisterFile_32.registers[3], uut.u_DataMemory_32.memory[2], uut.u_InstructionMemory_32.memory[5]);
    $finish;
  end
endmodule
