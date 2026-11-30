module ImmediateGenerator_Vetorial (
    input  wire [31:0] Instruction,
    output reg  [31:0] Immediate,
    output wire        IsVec        // 1 = a instrucao e vetorial de formato I ou U
);

    wire [6:0]  opcode = Instruction[6:0];
    wire [1:0]  vs     = Instruction[31:30];                         // tamanho do campo
    wire [31:0] imm10  = {{22{Instruction[29]}}, Instruction[29:20]};  // 10 bits com sinal

    assign IsVec = (opcode == 7'b0101011) || (opcode == 7'b1011011);

    always @(*) begin
        case (opcode)
            7'b0101011: begin                      // formato I: vaddi, vslli, vsrli
                case (vs)
                    2'b00:   Immediate = {8{imm10[3:0]}};
                    2'b01:   Immediate = {4{imm10[7:0]}};
                    2'b10:   Immediate = {2{imm10[15:0]}};
                    default: Immediate = imm10;
                endcase
            end
            7'b1011011: Immediate = {2'b00, Instruction[29:12], 12'b0};  // formato U: vauipc
            default:    Immediate = 32'b0;
        endcase
    end

endmodule