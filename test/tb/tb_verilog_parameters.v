// HDLRegression:tb
module tb_verilog_parameters #(
    parameter GC_TESTCASE = "DEFAULT",
    parameter WIDTH = 2
);
    wire [31:0] result;

    parameterized_design #(.WIDTH(WIDTH)) dut (.result(result));

    initial begin
        if (GC_TESTCASE == "parameter_check") begin
            #1;
            if (result == WIDTH * 3)
                $display("PASS WIDTH=%0d RESULT=%0d", WIDTH, result);
            else
                $display("FAIL WIDTH=%0d RESULT=%0d", WIDTH, result);
        end
    end
endmodule
