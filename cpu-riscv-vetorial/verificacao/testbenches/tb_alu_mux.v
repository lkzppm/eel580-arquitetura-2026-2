module tb4;  // ALUOutputMux_32 e ImmediateMux_32
    reg  [31:0] ImmS, ImmV, RS, RV;
        reg         CS, OS, IsVec;
    reg  [7:0]  CV, OV;
    wire [31:0] Imm, Res;
    wire        Zero;
    wire [7:0]  Car, Ovf;

    ImmediateMux_32 m1 (.IsVec(IsVec), .ImmVector(ImmV), .ImmScalar(ImmS), .Immediate(Imm));
    ALUOutputMux_32 m2 (.ResultS(RS), .CarryS(CS), .OverflowS(OS), .ResultV(RV), .CarryV(CV),
                        .OverflowV(OV), .IsVec(IsVec), .Result(Res), .Zero(Zero), .Carry(Car), .Overflow(Ovf));

    initial begin
        ImmS = 32'h11111111; ImmV = 32'h22222222;
        IsVec = 1; #1 $display("imediato com IsVec = 1 : %h", Imm);
        IsVec = 0; #1 $display("imediato com IsVec = 0 : %h", Imm);

        RS = 32'hAAAAAAAA; CS = 1; OS = 0;
        RV = 32'hBBBBBBBB; CV = 8'h22; OV = 8'h80;
        IsVec = 1; #1 $display("saida vetorial : res=%h carry=%h ovf=%h zero=%b", Res, Car, Ovf, Zero);
        IsVec = 0; #1 $display("saida escalar  : res=%h carry=%h ovf=%h zero=%b", Res, Car, Ovf, Zero);
        RS = 32'h0; IsVec = 0; #1 $display("resultado zero  : res=%h zero=%b", Res, Zero);
        $finish;
    end
endmodule