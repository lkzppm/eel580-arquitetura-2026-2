module tb2;
    reg  [31:0] I;
    wire [31:0] Imm;
    ImmediateGenerator_Vetorial u (.Instruction(I), .Immediate(Imm));
    initial begin
        I = 32'h405000AB; #1 $display("vaddi.8  x1,x0,5   : %h", Imm);
        I = 32'h3FF000AB; #1 $display("vaddi.4  x1,x0,-1  : %h", Imm);
        I = 32'hBFE000AB; #1 $display("vaddi.16 x1,x0,-2  : %h", Imm);
        I = 32'h400012DB; #1 $display("vauipc.8 x5,1      : %h", Imm);
        $finish;
    end
endmodule