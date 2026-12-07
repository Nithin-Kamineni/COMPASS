module attributes {torch.debug_module_name = "ConvTranspose2d"} {
  func.func @forward(%arg0: tensor<1x64x112x112xf32>) -> tensor<1x128x112x112xf32> {
    %cst = arith.constant 0.000000e+00 : f32
    %cst_0 = arith.constant dense<1.000000e+00> : tensor<128x64x1x1xf32>
    %0 = tensor.empty() : tensor<1x128x112x112xf32>
    %1 = linalg.fill ins(%cst : f32) outs(%0 : tensor<1x128x112x112xf32>) -> tensor<1x128x112x112xf32>
    %2 = linalg.conv_2d_nchw_fchw {dilations = dense<1> : vector<2xi64>, num_banks = 65536 : i32, strides = dense<1> : vector<2xi64>, transposed_conv = "ConvTranspose2d(64,32,k=2,s=2) polyphase"} ins(%arg0, %cst_0 : tensor<1x64x112x112xf32>, tensor<128x64x1x1xf32>) outs(%1 : tensor<1x128x112x112xf32>) -> tensor<1x128x112x112xf32>
    return %2 : tensor<1x128x112x112xf32>
  }
}
