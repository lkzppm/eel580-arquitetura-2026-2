`timescale 1ns/1ps
// Testbench do RegisterFile_32: escrita, x0 fixo, pausa (Enable = 0),
// encaminhamento WB -> ID e reset.
// iverilog -o rf_tb ../RegisterFile_32.v RegisterFile_32_tb.v && vvp rf_tb
module RegisterFile_32_tb;
    reg clk = 0, reset = 0, RegWrite = 0, Enable = 1;
    reg  [4:0]  rs1 = 0, rs2 = 0, rd = 0;
    reg  [31:0] WriteData = 0;
    wire [31:0] ReadData1, ReadData2, DebugX1, DebugX2, DebugX3, DebugX4;
    integer erros = 0;

    RegisterFile_32 uut (
        .clk(clk), .reset(reset), .RegWrite(RegWrite),
        .rs1(rs1), .rs2(rs2), .rd(rd), .WriteData(WriteData),
        .ReadData1(ReadData1), .ReadData2(ReadData2),
        .DebugX3(DebugX3), .DebugX4(DebugX4), .DebugX1(DebugX1),
        .Enable(Enable), .DebugX2(DebugX2)
    );

    always #5 clk = ~clk;

    task confere(input [31:0] obtido, input [31:0] esperado, input [8*40:1] nome);
        if (obtido !== esperado) begin
            $display("ERRO %0s: %h (esperado %h)", nome, obtido, esperado);
            erros = erros + 1;
        end
    endtask

    initial begin
        reset = 1; #2 reset = 0;

        // escreve 42 em x5
        @(negedge clk) begin rd = 5; WriteData = 42; RegWrite = 1; end
        @(negedge clk) RegWrite = 0;
        rs1 = 5; #1 confere(ReadData1, 42, "x5 apos escrita");

        // x0 continua zero
        @(negedge clk) begin rd = 0; WriteData = 99; RegWrite = 1; end
        @(negedge clk) RegWrite = 0;
        rs2 = 0; #1 confere(ReadData2, 0, "x0 fixo em zero");

        // encaminhamento WB -> ID: leitura do mesmo registrador no ciclo da escrita
        @(negedge clk) begin rd = 3; WriteData = 32'h1234; RegWrite = 1; rs1 = 3; end
        #1 confere(ReadData1, 32'h1234, "bypass WB->ID");
        @(negedge clk) RegWrite = 0;
        #1 confere(DebugX3, 32'h1234, "DebugX3");

        // pausa: com Enable = 0 nada e escrito
        @(negedge clk) begin Enable = 0; rd = 1; WriteData = 7; RegWrite = 1; end
        @(negedge clk) begin RegWrite = 0; Enable = 1; end
        #1 confere(DebugX1, 0, "x1 sem escrita durante a pausa");

        // reset zera tudo
        reset = 1; #1 reset = 0;
        #1 confere(DebugX3, 0, "x3 apos reset");

        if (erros == 0) $display("RegisterFile_32: todos os testes passaram");
        else            $fatal(1, "RegisterFile_32: %0d erro(s)", erros);
        $finish;
    end
endmodule
