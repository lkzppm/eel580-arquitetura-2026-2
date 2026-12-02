module tb5;
    reg  [31:0] I, ImmS;
    wire [31:0] ImmV, Imm;
    wire        IsVec;
    ImmediateGenerator_Vetorial g (.Instruction(I), .Immediate(ImmV), .IsVec(IsVec));
    ImmediateMux_32 m (.IsVec(IsVec), .ImmVector(ImmV), .ImmScalar(ImmS), .Immediate(Imm));
    initial begin
        ImmS = 32'h000000AA;
        I = 32'h405000AB; #1 $display("vaddi.8 x1,x0,5 : IsVec=%b imediato=%h", IsVec, Imm);
        I = 32'h00500093; #1 $display("addi    x1,x0,5 : IsVec=%b imediato=%h", IsVec, Imm);
        $finish;
    end
endmodule