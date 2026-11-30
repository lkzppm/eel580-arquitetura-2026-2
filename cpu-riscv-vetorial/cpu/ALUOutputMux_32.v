module ALUOutputMux_32 (
    input  wire [31:0] ResultS,    // da ALU escalar
    input  wire        CarryS,
    input  wire        OverflowS,
    input  wire [31:0] ResultV,    // da ALU vetorial
    input  wire [7:0]  CarryV,
    input  wire [7:0]  OverflowV,
    input  wire        IsVec,      // bit 4 do ALUControl

    output wire [31:0] Result,
    output wire        Zero,
    output wire [7:0]  Carry,
    output wire [7:0]  Overflow
);

    assign Result   = IsVec ? ResultV   : ResultS;
    assign Carry    = IsVec ? CarryV    : {7'b0, CarryS};
    assign Overflow = IsVec ? OverflowV : {7'b0, OverflowS};
    assign Zero     = (Result == 32'b0);

endmodule