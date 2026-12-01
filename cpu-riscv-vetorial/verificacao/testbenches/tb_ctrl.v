module tb3;
    reg  [31:0] I;
    wire [6:0]  opcode, funct7;
    wire [4:0]  rs1, rs2, rd;
    wire [2:0]  funct3;
    wire        U1, U2, RegWrite, ALUSrc, MemRead, MemWrite, MemToReg, Branch, Jump;
    wire [1:0]  ALUOp;
    wire [7:0]  ALUControl;

    InstructionDecoder_32 d (.Instruction(I), .opcode(opcode), .rs1(rs1), .rs2(rs2), .rd(rd),
                             .funct3(funct3), .funct7(funct7), .UsesRs1(U1), .UsesRs2(U2));
    ControlUnit_32 c (.opcode(opcode), .RegWrite(RegWrite), .ALUSrc(ALUSrc), .MemRead(MemRead),
                      .MemWrite(MemWrite), .MemToReg(MemToReg), .Branch(Branch), .Jump(Jump), .ALUOp(ALUOp));
    ALUControl_32 a (.ALUOp(ALUOp), .opcode(opcode), .funct3(funct3), .funct7(funct7), .ALUControl(ALUControl));

    initial begin
        I = 32'h003100B3; #1 $display("add     x1,x2,x3 : ALUCtrl=%h RegW=%b ALUSrc=%b Rs1=%b Rs2=%b", ALUControl, RegWrite, ALUSrc, U1, U2);
        I = 32'h0220818B; #1 $display("vadd.8  x3,x1,x2 : ALUCtrl=%h RegW=%b ALUSrc=%b Rs1=%b Rs2=%b", ALUControl, RegWrite, ALUSrc, U1, U2);
        I = 32'h4420818B; #1 $display("vsub.16 x3,x1,x2 : ALUCtrl=%h RegW=%b ALUSrc=%b Rs1=%b Rs2=%b", ALUControl, RegWrite, ALUSrc, U1, U2);
        I = 32'h405000AB; #1 $display("vaddi.8 x1,x0,5  : ALUCtrl=%h RegW=%b ALUSrc=%b Rs1=%b Rs2=%b", ALUControl, RegWrite, ALUSrc, U1, U2);
        I = 32'h400012DB; #1 $display("vauipc.8 x5,1    : ALUCtrl=%h RegW=%b ALUSrc=%b Rs1=%b Rs2=%b", ALUControl, RegWrite, ALUSrc, U1, U2);
        $finish;
    end
endmodule