module ImmediateMux_32 (
    input  wire        IsVec,
    input  wire [31:0] ImmVector,
    input  wire [31:0] ImmScalar,
    output wire [31:0] Immediate
);

    assign Immediate = IsVec ? ImmVector : ImmScalar;

endmodule