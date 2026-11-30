module parameterized_design #(
    parameter WIDTH = 1
) (
    output [31:0] result
);
    assign result = WIDTH * 3;
endmodule
