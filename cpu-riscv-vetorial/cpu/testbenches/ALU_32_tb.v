`timescale 1ns/1ps
// Testbench da ALU_32: confere as 8 operacoes, a flag Zero e as saidas de
// depuracao Carry e Overflow.
// iverilog -o alu_tb ../ALU_32.v ALU_32_tb.v && vvp alu_tb
module ALU_32_tb;
    reg  [31:0] A, B;
    reg  [3:0]  ALUControl;
    wire [31:0] Result;
    wire        Zero, Carry, Overflow;
    integer erros = 0;

    ALU_32 uut (.A(A), .B(B), .ALUControl(ALUControl), .Result(Result), .Zero(Zero),
                .Carry(Carry), .Overflow(Overflow));

    task confere(input [3:0] op, input [31:0] a, input [31:0] b, input [31:0] esperado,
                 input cy, input ov);
        begin
            ALUControl = op; A = a; B = b; #1;
            if (Result !== esperado || Zero !== (esperado == 0) || Carry !== cy || Overflow !== ov) begin
                $display("ERRO op=%b A=%h B=%h: Result=%h Zero=%b Carry=%b Overflow=%b (esperado %h, %b, %b)",
                         op, a, b, Result, Zero, Carry, Overflow, esperado, cy, ov);
                erros = erros + 1;
            end
        end
    endtask

    initial begin
        confere(4'b0000, 32'hF0F0F0F0, 32'h0FF00FF0, 32'h00F000F0, 0, 0); // AND
        confere(4'b0001, 32'hF0F0F0F0, 32'h0FF00FF0, 32'hFFF0FFF0, 0, 0); // OR
        confere(4'b0010, 32'd5,        32'd3,        32'd8,        0, 0); // ADD
        confere(4'b0010, 32'hFFFFFFFF, 32'd1,        32'd0,        1, 0); // ADD: carry, Zero = 1
        confere(4'b0010, 32'h7FFFFFFF, 32'd1,        32'h80000000, 0, 1); // ADD: overflow positivo
        confere(4'b0010, 32'h80000000, 32'h80000000, 32'd0,        1, 1); // ADD: carry e overflow
        confere(4'b0110, 32'd3,        32'd5,        32'hFFFFFFFE, 0, 0); // SUB negativo: houve emprestimo
        confere(4'b0110, 32'd7,        32'd7,        32'd0,        1, 0); // SUB igual: sem emprestimo, Zero = 1
        confere(4'b0110, 32'h80000000, 32'd1,        32'h7FFFFFFF, 1, 1); // SUB: overflow negativo
        confere(4'b0011, 32'hAAAA5555, 32'hFFFF0000, 32'h55555555, 0, 0); // XOR
        confere(4'b0100, 32'h80000001, 32'd33,       32'h00000002, 0, 0); // SLL usa B[4:0]
        confere(4'b0101, 32'h80000000, 32'd31,       32'h00000001, 0, 0); // SRL logico
        confere(4'b0111, 32'h12345678, 32'hABCDE000, 32'hABCDE000, 0, 0); // LUI: Result = B
        confere(4'b1000, 32'd5,        32'd3,        32'd0,        0, 0); // codigo invalido
        if (erros == 0) $display("ALU_32: todos os testes passaram");
        else            $fatal(1, "ALU_32: %0d erro(s)", erros);
        $finish;
    end
endmodule
