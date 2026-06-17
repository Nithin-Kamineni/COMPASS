#map = affine_map<(d0, d1) -> (d0, d1)>
#map1 = affine_map<(d0, d1) -> (d1)>
module attributes {torch.debug_module_name = "Linear"} {
  func.func @forward(%arg0: tensor<1x1280xf32>) -> tensor<1x1000xf32> {
    %cst = arith.constant 0.000000e+00 : f32
    %cst_0 = arith.constant dense<1.000000e+00> : tensor<1000x1280xf32>
    %cst_1 = arith.constant dense<1.000000e+00> : tensor<1000xf32>
    %0 = tensor.empty() : tensor<1280x1000xf32>
    %transposed = linalg.transpose ins(%cst_0 : tensor<1000x1280xf32>) outs(%0 : tensor<1280x1000xf32>) permutation = [1, 0] 
    %1 = tensor.empty() : tensor<1x1000xf32>
    %2 = linalg.fill ins(%cst : f32) outs(%1 : tensor<1x1000xf32>) -> tensor<1x1000xf32>
    %3 = linalg.matmul {global_layer_idx = 0 : i32, layer_group = 0 : i32, num_banks = 85536 : i32, type_layer_idx = 0 : i32} ins(%arg0, %transposed : tensor<1x1280xf32>, tensor<1280x1000xf32>) outs(%2 : tensor<1x1000xf32>) -> tensor<1x1000xf32>
    %4 = linalg.generic {indexing_maps = [#map, #map1, #map], iterator_types = ["parallel", "parallel"]} ins(%3, %cst_1 : tensor<1x1000xf32>, tensor<1000xf32>) outs(%1 : tensor<1x1000xf32>) {
    ^bb0(%in: f32, %in_2: f32, %out: f32):
      %5 = arith.addf %in, %in_2 : f32
      linalg.yield %5 : f32
    } -> tensor<1x1000xf32>
    return %4 : tensor<1x1000xf32>
  }
}
