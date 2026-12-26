// Registered digital controller. Reset is active-high and synchronous.
module digital_controller (
    input  wire clk,
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output reg  output_signal
);
    always @(posedge clk) begin
        if (reset)
            output_signal <= 1'b0;
        else if (enable)
            output_signal <= input_a & input_b;
        else
            output_signal <= 1'b0;
    end
endmodule
