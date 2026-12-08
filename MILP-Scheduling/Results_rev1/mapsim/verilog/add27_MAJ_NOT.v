// converted from add27_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 ,
    n26 , n27 , n28 , n29 , n30 , n31 , n32 , n33 , n34 , n35 , n36 , n37 ,
    n38 , n39 , n40 , n41 , n42 , n43 , n44 , n45 , n46 , n47 , n48 , n49 ,
    n50 , n51 , n52 , n53 , n54 , n55 , po0 , po1 , po2 , po3 , po4 , po5 ,
    po6 , po7 , po8 , po9 , po10 , po11 , po12 , po13 , po14 , po15 , po16 , po17 ,
    po18 , po19 , po20 , po21 , po22 , po23 , po24 , po25 , po26 , po27 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 ,
    n26 , n27 , n28 , n29 , n30 , n31 , n32 , n33 , n34 , n35 , n36 , n37 ,
    n38 , n39 , n40 , n41 , n42 , n43 , n44 , n45 , n46 , n47 , n48 , n49 ,
    n50 , n51 , n52 , n53 , n54 , n55 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 , po8 , po9 , po10 , po11 ,
    po12 , po13 , po14 , po15 , po16 , po17 , po18 , po19 , po20 , po21 , po22 , po23 ,
    po24 , po25 , po26 , po27 ;
  wire n84 , n85 , n86 , n87 , n88 , n89 , n90 , n91 , n92 , n93 , n94 , n95 ,
    n96 , n97 , n98 , n99 , n100 , n101 , n102 , n103 , n104 , n105 , n106 , n107 ,
    n108 , n109 , n110 , n111 , n112 , n113 , n114 , n115 , n116 , n117 , n118 , n119 ,
    n120 , n121 , n122 , n123 , n124 , n125 , n126 , n127 , n128 , n129 , n130 , n131 ,
    n132 , n133 , n134 , n135 , n136 , n137 , n138 , n139 , n140 , n141 , n142 , n143 ,
    n144 , n145 , n146 , n147 , n148 , n149 , n150 , n151 , n152 , n153 , n154 , n155 ,
    n156 , n157 , n158 , n159 , n160 , n161 , n162 , n163 , n164 , n165 , n166 , n167 ,
    n168 , n169 , n170 , n171 , n172 , n173 , n174 , n175 , n176 , n177 , n178 , n179 ,
    n180 , n181 , n182 , n183 , n184 , n185 , n186 , n187 , n188 , n189 , n190 , n191 ,
    n192 , n69 , n193 , n194 , n195 , n196 , n197 , n198 , n199 , n200 , n201 , n202 ,
    n70 , n203 , n204 , n205 , n206 , n207 , n208 , n209 , n210 , n211 , n212 , n71 ,
    n213 , n214 , n215 , n216 , n217 , n218 , n219 , n220 , n221 , n222 , n72 , n223 ,
    n224 , n225 , n226 , n227 , n228 , n229 , n230 , n231 , n232 , n73 , n233 , n234 ,
    n235 , n236 , n237 , n238 , n239 , n240 , n241 , n242 , n74 , n243 , n244 , n245 ,
    n246 , n247 , n248 , n249 , n250 , n251 , n252 , n75 , n253 , n254 , n255 , n256 ,
    n257 , n258 , n259 , n260 , n261 , n262 , n76 , n263 , n264 , n265 , n266 , n267 ,
    n268 , n269 , n270 , n271 , n272 , n77 , n273 , n274 , n275 , n276 , n277 , n278 ,
    n279 , n280 , n281 , n282 , n78 , n283 , n284 , n285 , n286 , n287 , n288 , n289 ,
    n290 , n291 , n292 , n79 , n293 , n294 , n295 , n296 , n297 , n298 , n299 , n300 ,
    n301 , n302 , n80 , n303 , n304 , n305 , n306 , n307 , n308 , n309 , n310 , n311 ,
    n312 , n81 , n313 , n314 , n315 , n316 , n317 , n318 , n319 , n320 , n321 , n322 ,
    n82 , n323 , n56 , n83 , n324 , n57 , n325 , n58 , n326 , n59 , n327 , n60 ,
    n328 , n61 , n329 , n62 , n330 , n331 , n332 , n333 , n63 , n334 , n64 , n335 ,
    n336 , n337 , n338 , n65 , n339 , n66 , n340 , n341 , n342 , n343 , n67 , n344 ,
    n68 ;
  assign n84 = ~n2 ;
  assign n85 = ~n29 ;
  assign n86 = n14 & n41 ;
  assign n87 = ~n86 ;
  assign n88 = n13 & n40 ;
  assign n89 = ~n88 ;
  assign n90 = n13 | n40 ;
  assign n91 = ~n90 ;
  assign n92 = n12 & n39 ;
  assign n93 = ~n92 ;
  assign n94 = n12 | n39 ;
  assign n95 = ~n94 ;
  assign n96 = n93 & n94 ;
  assign n97 = n92 | n95 ;
  assign n98 = n11 & n38 ;
  assign n99 = ~n98 ;
  assign n100 = n11 | n38 ;
  assign n101 = ~n100 ;
  assign n102 = n10 & n37 ;
  assign n103 = ~n102 ;
  assign n104 = n9 & n36 ;
  assign n105 = ~n104 ;
  assign n106 = n9 | n36 ;
  assign n107 = ~n106 ;
  assign n108 = n8 & n35 ;
  assign n109 = ~n108 ;
  assign n110 = n8 | n35 ;
  assign n111 = n109 & n110 ;
  assign n112 = n7 & n34 ;
  assign n113 = ~n112 ;
  assign n114 = n6 & n33 ;
  assign n115 = ~n114 ;
  assign n116 = n6 | n33 ;
  assign n117 = ~n116 ;
  assign n118 = n115 & n116 ;
  assign n119 = n114 | n117 ;
  assign n120 = n5 & n32 ;
  assign n121 = ~n120 ;
  assign n122 = n4 & n31 ;
  assign n123 = ~n122 ;
  assign n124 = n4 | n31 ;
  assign n125 = ~n124 ;
  assign n126 = n123 & n124 ;
  assign n127 = n122 | n125 ;
  assign n128 = n3 & n30 ;
  assign n129 = ~n128 ;
  assign n130 = n2 & n29 ;
  assign n131 = n84 | n85 ;
  assign n132 = n3 | n30 ;
  assign n133 = ~n132 ;
  assign n134 = n129 & n132 ;
  assign n135 = n128 | n133 ;
  assign n136 = n131 | n135 ;
  assign n137 = ( n3 & n30 ) | ( n3 & n130 ) | ( n30 & n130 ) ;
  assign n138 = ~n137 ;
  assign n139 = n127 | n138 ;
  assign n140 = ( n4 & n31 ) | ( n4 & n137 ) | ( n31 & n137 ) ;
  assign n141 = ~n140 ;
  assign n142 = n5 | n32 ;
  assign n143 = ~n142 ;
  assign n144 = n121 & n142 ;
  assign n145 = n120 | n143 ;
  assign n146 = n141 | n145 ;
  assign n147 = ( n5 & n32 ) | ( n5 & n140 ) | ( n32 & n140 ) ;
  assign n148 = ~n147 ;
  assign n149 = n119 | n148 ;
  assign n150 = ( n6 & n33 ) | ( n6 & n147 ) | ( n33 & n147 ) ;
  assign n151 = ~n150 ;
  assign n152 = n7 | n34 ;
  assign n153 = ~n152 ;
  assign n154 = n113 & n152 ;
  assign n155 = n112 | n153 ;
  assign n156 = n151 | n155 ;
  assign n157 = ( n7 & n34 ) | ( n7 & n150 ) | ( n34 & n150 ) ;
  assign n158 = n111 & n157 ;
  assign n159 = ~n158 ;
  assign n160 = ( n8 & n35 ) | ( n8 & n157 ) | ( n35 & n157 ) ;
  assign n161 = ~n160 ;
  assign n162 = ( n9 & n36 ) | ( n9 & n160 ) | ( n36 & n160 ) ;
  assign n163 = ~n162 ;
  assign n164 = n10 | n37 ;
  assign n165 = ~n164 ;
  assign n166 = n103 & n164 ;
  assign n167 = n102 | n165 ;
  assign n168 = n163 | n167 ;
  assign n169 = ( n10 & n37 ) | ( n10 & n162 ) | ( n37 & n162 ) ;
  assign n170 = ~n169 ;
  assign n171 = ( n11 & n38 ) | ( n11 & n169 ) | ( n38 & n169 ) ;
  assign n172 = ~n171 ;
  assign n173 = n97 | n172 ;
  assign n174 = ( n12 & n39 ) | ( n12 & n171 ) | ( n39 & n171 ) ;
  assign n175 = ~n174 ;
  assign n176 = ( n13 & n40 ) | ( n13 & n174 ) | ( n40 & n174 ) ;
  assign n177 = ~n176 ;
  assign n178 = n14 | n41 ;
  assign n179 = ~n178 ;
  assign n180 = n87 & n178 ;
  assign n181 = n86 | n179 ;
  assign n182 = n177 | n181 ;
  assign n183 = ( n14 & n41 ) | ( n14 & n176 ) | ( n41 & n176 ) ;
  assign n184 = ~n183 ;
  assign n185 = n15 | n42 ;
  assign n186 = ~n185 ;
  assign n187 = n15 & n42 ;
  assign n188 = ~n187 ;
  assign n189 = n185 & n188 ;
  assign n190 = n186 | n187 ;
  assign n191 = n183 & n190 ;
  assign n192 = n184 & n189 ;
  assign n69 = n191 | n192 ;
  assign n193 = ( n15 & n42 ) | ( n15 & n183 ) | ( n42 & n183 ) ;
  assign n194 = ~n193 ;
  assign n195 = n16 | n43 ;
  assign n196 = ~n195 ;
  assign n197 = n16 & n43 ;
  assign n198 = ~n197 ;
  assign n199 = n195 & n198 ;
  assign n200 = n196 | n197 ;
  assign n201 = n194 | n200 ;
  assign n202 = n193 | n199 ;
  assign n70 = n201 & n202 ;
  assign n203 = ( n16 & n43 ) | ( n16 & n193 ) | ( n43 & n193 ) ;
  assign n204 = ~n203 ;
  assign n205 = n17 | n44 ;
  assign n206 = ~n205 ;
  assign n207 = n17 & n44 ;
  assign n208 = ~n207 ;
  assign n209 = n205 & n208 ;
  assign n210 = n206 | n207 ;
  assign n211 = n203 & n210 ;
  assign n212 = n204 & n209 ;
  assign n71 = n211 | n212 ;
  assign n213 = ( n17 & n44 ) | ( n17 & n203 ) | ( n44 & n203 ) ;
  assign n214 = ~n213 ;
  assign n215 = n18 | n45 ;
  assign n216 = ~n215 ;
  assign n217 = n18 & n45 ;
  assign n218 = ~n217 ;
  assign n219 = n215 & n218 ;
  assign n220 = n216 | n217 ;
  assign n221 = n214 | n220 ;
  assign n222 = n213 | n219 ;
  assign n72 = n221 & n222 ;
  assign n223 = ( n18 & n45 ) | ( n18 & n213 ) | ( n45 & n213 ) ;
  assign n224 = ~n223 ;
  assign n225 = n19 & n46 ;
  assign n226 = ~n225 ;
  assign n227 = n19 | n46 ;
  assign n228 = ~n227 ;
  assign n229 = n226 & n227 ;
  assign n230 = n225 | n228 ;
  assign n231 = n223 & n230 ;
  assign n232 = n224 & n229 ;
  assign n73 = n231 | n232 ;
  assign n233 = ( n19 & n46 ) | ( n19 & n223 ) | ( n46 & n223 ) ;
  assign n234 = ~n233 ;
  assign n235 = n20 | n47 ;
  assign n236 = ~n235 ;
  assign n237 = n20 & n47 ;
  assign n238 = ~n237 ;
  assign n239 = n235 & n238 ;
  assign n240 = n236 | n237 ;
  assign n241 = n234 | n240 ;
  assign n242 = n233 | n239 ;
  assign n74 = n241 & n242 ;
  assign n243 = ( n20 & n47 ) | ( n20 & n233 ) | ( n47 & n233 ) ;
  assign n244 = ~n243 ;
  assign n245 = n21 | n48 ;
  assign n246 = ~n245 ;
  assign n247 = n21 & n48 ;
  assign n248 = ~n247 ;
  assign n249 = n245 & n248 ;
  assign n250 = n246 | n247 ;
  assign n251 = n243 & n250 ;
  assign n252 = n244 & n249 ;
  assign n75 = n251 | n252 ;
  assign n253 = ( n21 & n48 ) | ( n21 & n243 ) | ( n48 & n243 ) ;
  assign n254 = ~n253 ;
  assign n255 = n22 | n49 ;
  assign n256 = ~n255 ;
  assign n257 = n22 & n49 ;
  assign n258 = ~n257 ;
  assign n259 = n255 & n258 ;
  assign n260 = n256 | n257 ;
  assign n261 = n254 | n260 ;
  assign n262 = n253 | n259 ;
  assign n76 = n261 & n262 ;
  assign n263 = ( n22 & n49 ) | ( n22 & n253 ) | ( n49 & n253 ) ;
  assign n264 = ~n263 ;
  assign n265 = n23 | n50 ;
  assign n266 = ~n265 ;
  assign n267 = n23 & n50 ;
  assign n268 = ~n267 ;
  assign n269 = n265 & n268 ;
  assign n270 = n266 | n267 ;
  assign n271 = n263 & n270 ;
  assign n272 = n264 & n269 ;
  assign n77 = n271 | n272 ;
  assign n273 = ( n23 & n50 ) | ( n23 & n263 ) | ( n50 & n263 ) ;
  assign n274 = ~n273 ;
  assign n275 = n24 | n51 ;
  assign n276 = ~n275 ;
  assign n277 = n24 & n51 ;
  assign n278 = ~n277 ;
  assign n279 = n275 & n278 ;
  assign n280 = n276 | n277 ;
  assign n281 = n274 | n280 ;
  assign n282 = n273 | n279 ;
  assign n78 = n281 & n282 ;
  assign n283 = ( n24 & n51 ) | ( n24 & n273 ) | ( n51 & n273 ) ;
  assign n284 = ~n283 ;
  assign n285 = n25 | n52 ;
  assign n286 = ~n285 ;
  assign n287 = n25 & n52 ;
  assign n288 = ~n287 ;
  assign n289 = n285 & n288 ;
  assign n290 = n286 | n287 ;
  assign n291 = n283 & n290 ;
  assign n292 = n284 & n289 ;
  assign n79 = n291 | n292 ;
  assign n293 = ( n25 & n52 ) | ( n25 & n283 ) | ( n52 & n283 ) ;
  assign n294 = ~n293 ;
  assign n295 = n26 | n53 ;
  assign n296 = ~n295 ;
  assign n297 = n26 & n53 ;
  assign n298 = ~n297 ;
  assign n299 = n295 & n298 ;
  assign n300 = n296 | n297 ;
  assign n301 = n294 | n300 ;
  assign n302 = n293 | n299 ;
  assign n80 = n301 & n302 ;
  assign n303 = ( n26 & n53 ) | ( n26 & n293 ) | ( n53 & n293 ) ;
  assign n304 = ~n303 ;
  assign n305 = n27 | n54 ;
  assign n306 = ~n305 ;
  assign n307 = n27 & n54 ;
  assign n308 = ~n307 ;
  assign n309 = n305 & n308 ;
  assign n310 = n306 | n307 ;
  assign n311 = n303 & n310 ;
  assign n312 = n304 & n309 ;
  assign n81 = n311 | n312 ;
  assign n313 = ( n27 & n54 ) | ( n27 & n303 ) | ( n54 & n303 ) ;
  assign n314 = ~n313 ;
  assign n315 = n28 | n55 ;
  assign n316 = ~n315 ;
  assign n317 = n28 & n55 ;
  assign n318 = ~n317 ;
  assign n319 = n315 & n318 ;
  assign n320 = n316 | n317 ;
  assign n321 = n314 | n320 ;
  assign n322 = n313 | n319 ;
  assign n82 = n321 & n322 ;
  assign n323 = n2 | n29 ;
  assign n56 = n131 & n323 ;
  assign n83 = ( n28 & n55 ) | ( n28 & n313 ) | ( n55 & n313 ) ;
  assign n324 = n130 | n134 ;
  assign n57 = n136 & n324 ;
  assign n325 = n126 | n137 ;
  assign n58 = n139 & n325 ;
  assign n326 = n140 | n144 ;
  assign n59 = n146 & n326 ;
  assign n327 = n118 | n147 ;
  assign n60 = n149 & n327 ;
  assign n328 = n150 | n154 ;
  assign n61 = n156 & n328 ;
  assign n329 = n111 | n157 ;
  assign n62 = n159 & n329 ;
  assign n330 = n105 & n106 ;
  assign n331 = n104 | n107 ;
  assign n332 = n160 & n331 ;
  assign n333 = n161 & n330 ;
  assign n63 = n332 | n333 ;
  assign n334 = n162 | n166 ;
  assign n64 = n168 & n334 ;
  assign n335 = n99 & n100 ;
  assign n336 = n98 | n101 ;
  assign n337 = n169 & n336 ;
  assign n338 = n170 & n335 ;
  assign n65 = n337 | n338 ;
  assign n339 = n96 | n171 ;
  assign n66 = n173 & n339 ;
  assign n340 = n89 & n90 ;
  assign n341 = n88 | n91 ;
  assign n342 = n174 & n341 ;
  assign n343 = n175 & n340 ;
  assign n67 = n342 | n343 ;
  assign n344 = n176 | n180 ;
  assign n68 = n182 & n344 ;
  assign po0 = n56 ;
  assign po1 = n57 ;
  assign po2 = n58 ;
  assign po3 = n59 ;
  assign po4 = n60 ;
  assign po5 = n61 ;
  assign po6 = n62 ;
  assign po7 = n63 ;
  assign po8 = n64 ;
  assign po9 = n65 ;
  assign po10 = n66 ;
  assign po11 = n67 ;
  assign po12 = n68 ;
  assign po13 = n69 ;
  assign po14 = n70 ;
  assign po15 = n71 ;
  assign po16 = n72 ;
  assign po17 = n73 ;
  assign po18 = n74 ;
  assign po19 = n75 ;
  assign po20 = n76 ;
  assign po21 = n77 ;
  assign po22 = n78 ;
  assign po23 = n79 ;
  assign po24 = n80 ;
  assign po25 = n81 ;
  assign po26 = n82 ;
  assign po27 = n83 ;
endmodule
