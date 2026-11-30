module ALU_Vetorial (
    input  wire [31:0] A,
    input  wire [31:0] B,
    input  wire [3:0]  Op,       // 0010 soma, 0110 subtracao, 0100 SLL, 0101 SRL
    input  wire [1:0]  vs,       // tamanho do campo: 00=4, 01=8, 10=16, 11=32
    output reg  [31:0] Result,
    output reg  [7:0]  Carry,    // bit i = carry do campo que termina no bloco i
    output reg  [7:0]  Overflow  // bit i = estouro com sinal desse campo
);

    // ---------- Soma e subtracao por campos ----------
    reg [7:0] startf;            // blocos que comecam um campo
    reg [7:0] endf;              // blocos que terminam um campo
    always @(*) begin
        case (vs)
            2'b00:   begin startf = 8'b11111111; endf = 8'b11111111; end
            2'b01:   begin startf = 8'b01010101; endf = 8'b10101010; end
            2'b10:   begin startf = 8'b00010001; endf = 8'b10001000; end
            default: begin startf = 8'b00000001; endf = 8'b10000000; end
        endcase
    end

    wire        sub = (Op == 4'b0110);
    wire [31:0] vb  = sub ? ~B : B;

    reg [31:0] vsum;
    reg [7:0]  vcar;
    reg [7:0]  vovf;
    reg        c;
    reg [4:0]  t;
    integer    i;

    always @(*) begin
        c    = 1'b0;
        vsum = 32'b0;
        vcar = 8'b0;
        vovf = 8'b0;
        for (i = 0; i < 8; i = i + 1) begin
            if (startf[i]) c = sub;
            t = {1'b0, A[4*i +: 4]} + {1'b0, vb[4*i +: 4]} + {4'b0000, c};
            vsum[4*i +: 4] = t[3:0];
            c = t[4];
            if (endf[i]) begin
                vcar[i] = t[4];
                vovf[i] = (A[4*i + 3] == vb[4*i + 3]) && (t[3] != A[4*i + 3]);
            end
        end
    end

    // ---------- Deslocamentos por campo ----------
    wire       vsll = (Op == 4'b0100);
    reg [31:0] vshift;
    reg [31:0] tmp;
    integer    j;

    always @(*) begin
        vshift = 32'b0;
        tmp    = 32'b0;
        case (vs)
            2'b00: for (j = 0; j < 8; j = j + 1) begin
                       tmp = vsll ? ({28'b0, A[4*j +: 4]} << B[4*j +: 2])
                                  : ({28'b0, A[4*j +: 4]} >> B[4*j +: 2]);
                       vshift[4*j +: 4] = tmp[3:0];
                   end
            2'b01: for (j = 0; j < 4; j = j + 1) begin
                       tmp = vsll ? ({24'b0, A[8*j +: 8]} << B[8*j +: 3])
                                  : ({24'b0, A[8*j +: 8]} >> B[8*j +: 3]);
                       vshift[8*j +: 8] = tmp[7:0];
                   end
            2'b10: for (j = 0; j < 2; j = j + 1) begin
                       tmp = vsll ? ({16'b0, A[16*j +: 16]} << B[16*j +: 4])
                                  : ({16'b0, A[16*j +: 16]} >> B[16*j +: 4]);
                       vshift[16*j +: 16] = tmp[15:0];
                   end
            default: vshift = vsll ? (A << B[4:0]) : (A >> B[4:0]);
        endcase
    end

    // ---------- Escolha do resultado ----------
    always @(*) begin
        Carry    = 8'b0;
        Overflow = 8'b0;
        case (Op)
            4'b0010, 4'b0110: begin
                Result   = vsum;
                Carry    = vcar;
                Overflow = vovf;
            end
            4'b0100, 4'b0101: Result = vshift;
            default:          Result = 32'b0;
        endcase
    end

endmodule