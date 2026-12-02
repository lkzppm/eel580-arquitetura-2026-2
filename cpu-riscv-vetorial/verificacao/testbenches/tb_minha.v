module tb;
    reg  [31:0] A, B;
    reg  [3:0]  Op;
    reg  [1:0]  vs;
    wire [31:0] Result;
    wire [7:0]  Carry, Overflow;

    ALU_Vetorial u (.A(A), .B(B), .Op(Op), .vs(vs),
                    .Result(Result), .Carry(Carry), .Overflow(Overflow));

    initial begin
        A = 32'h3C7F00FF;  B = 32'h04810001;
        Op = 4'b0010;  vs = 2'b01;  #1 $display("vadd 8 bits : res=%h carry=%h ovf=%h", Result, Carry, Overflow);
        Op = 4'b0110;               #1 $display("vsub 8 bits : res=%h carry=%h ovf=%h", Result, Carry, Overflow);
        A = 32'h7F7F7F7F;  B = 32'h01010101;
        Op = 4'b0010;               #1 $display("vadd 8 bits : res=%h carry=%h ovf=%h", Result, Carry, Overflow);
        A = 32'h81FF0F40;  B = 32'h01020304;
        Op = 4'b0100;               #1 $display("vsll 8 bits : res=%h", Result);
        $finish;
    end
endmodule