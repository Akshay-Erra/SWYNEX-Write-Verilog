`timescale 1ns/1ps
module tb_digital_controller;
    reg clk = 0;
    reg reset = 0, enable = 0, input_a = 0, input_b = 0;
    wire output_signal;
    reg [4:0] vectors [0:15];
    reg previous_output;
    integer i;
    digital_controller dut(clk, reset, enable, input_a, input_b, output_signal);

    initial begin
        $readmemb("vectors.mem", vectors);
        for (i = 0; i < 16; i = i + 1) begin
            {reset, enable, input_a, input_b} = vectors[i][4:1];
            #1;
            // The registered output must remain stable before the next edge.
            if (i > 0 && output_signal !== previous_output)
                $fatal(1, "Output changed before clock edge at row %0d", i);
            #4 clk = 1;
            #1;
            if (output_signal !== vectors[i][0])
                $fatal(1, "Row %0d expected %b observed %b", i, vectors[i][0], output_signal);
            $display("ROW %0d expected=%b observed=%b PASS", i, vectors[i][0], output_signal);
            previous_output = output_signal;
            #4 clk = 0;
        end
        $display("SIMULATION PASS: 16 rows");
        $finish;
    end
endmodule
