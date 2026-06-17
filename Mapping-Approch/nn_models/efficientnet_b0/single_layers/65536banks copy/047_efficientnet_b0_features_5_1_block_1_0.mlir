module attributes {torch.debug_module_name = "Conv2d"} {
  func.func @forward(%arg0: tensor<1x672x14x14xf32>) -> tensor<1x672x14x14xf32> {
    %cst = arith.constant 0.000000e+00 : f32
    %cst_0 = arith.constant dense<1.000000e+00> : tensor<672x1x5x5xf32>
    %padded = tensor.pad %arg0 low[0, 0, 2, 2] high[0, 0, 2, 2] {
    ^bb0(%arg1: index, %arg2: index, %arg3: index, %arg4: index):
      tensor.yield %cst : f32
    } : tensor<1x672x14x14xf32> to tensor<1x672x18x18xf32>
    %0 = tensor.empty() : tensor<1x672x14x14xf32>
    %1 = linalg.fill ins(%cst : f32) outs(%0 : tensor<1x672x14x14xf32>) -> tensor<1x672x14x14xf32>
    %collapsed = tensor.collapse_shape %cst_0 [[0, 1], [2], [3]] : tensor<672x1x5x5xf32> into tensor<672x5x5xf32>
    %2 = linalg.depthwise_conv_2d_nchw_chw {dilations = dense<1> : vector<2xi64>, num_banks = 85536 : i32, strides = dense<1> : vector<2xi64>} ins(%padded, %collapsed : tensor<1x672x18x18xf32>, tensor<672x5x5xf32>) outs(%1 : tensor<1x672x14x14xf32>) -> tensor<1x672x14x14xf32>
    return %2 : tensor<1x672x14x14xf32>
  }
}
