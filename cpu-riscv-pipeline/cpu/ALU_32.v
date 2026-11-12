module ALU_32 (
    input  wire [31:0] A,
    input  wire [31:0] B,
    input  wire [3:0]  ALUControl,
    output reg  [31:0] Result,
    output wire        Zero,
    // Saidas de depuracao (estado interno do somador/subtrator)
    output reg         Carry,     // ADD: carry-out; SUB: 1 = sem emprestimo (A >= B sem sinal)
    output reg         Overflow   // estouro com sinal em ADD e SUB
);

    // Soma e subtracao em 33 bits para expor o carry-out.
    // A subtracao e feita como A + ~B + 1, como num somador com inversor em B.
    wire [32:0] soma = {1'b0, A} + {1'b0, B};
    wire [32:0] dif  = {1'b0, A} + {1'b0, ~B} + 33'd1;

    always @(*) begin
        Carry    = 1'b0;
        Overflow = 1'b0;
        case (ALUControl)
            4'b0000: Result = A & B;       // AND
            4'b0001: Result = A | B;       // OR
            4'b0010: begin                 // ADD
                Result   = soma[31:0];
                Carry    = soma[32];
                Overflow = (A[31] == B[31]) && (soma[31] != A[31]);
            end
            4'b0110: begin                 // SUB
                Result   = dif[31:0];
                Carry    = dif[32];
                Overflow = (A[31] != B[31]) && (dif[31] != A[31]);
            end
            4'b0011: Result = A ^ B;       // XOR
            4'b0100: Result = A << B[4:0]; // SLL
            4'b0101: Result = A >> B[4:0]; // SRL
            4'b0111: Result = B;           // LUI
            default: Result = 32'b0;
        endcase
    end

    assign Zero = (Result == 32'b0);

endmodule
