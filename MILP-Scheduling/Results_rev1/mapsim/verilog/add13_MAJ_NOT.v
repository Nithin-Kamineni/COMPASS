// converted from add13_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 ,
    n26 , n27 , po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 , po8 , po9 ,
    po10 , po11 , po12 , po13 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , n13 ,
    n14 , n15 , n16 , n17 , n18 , n19 , n20 , n21 , n22 , n23 , n24 , n25 ,
    n26 , n27 ;
  output po0 , po1 , po2 , po3 , po4 , po5 , po6 , po7 , po8 , po9 , po10 , po11 ,
    po12 , po13 ;
  wire n42 , n43 , n44 , n45 , n46 , n28 , n47 , n48 , n49 , n50 , n51 , n52 ,
    n53 , n54 , n55 , n56 , n57 , n58 , n59 , n60 , n61 , n62 , n63 , n64 ,
    n65 , n66 , n67 , n68 , n69 , n70 , n71 , n72 , n73 , n74 , n75 , n76 ,
    n77 , n78 , n79 , n80 , n81 , n82 , n83 , n84 , n85 , n86 , n87 , n88 ,
    n89 , n90 , n91 , n92 , n93 , n94 , n95 , n96 , n97 , n98 , n99 , n100 ,
    n101 , n102 , n103 , n104 , n105 , n106 , n107 , n108 , n109 , n110 , n111 , n112 ,
    n113 , n114 , n115 , n116 , n117 , n118 , n119 , n120 , n121 , n122 , n123 , n124 ,
    n125 , n126 , n127 , n128 , n129 , n130 , n131 , n132 , n133 , n134 , n135 , n136 ,
    n137 , n138 , n139 , n140 , n141 , n142 , n143 , n144 , n41 , n145 , n29 , n146 ,
    n30 , n147 , n31 , n148 , n32 , n149 , n33 , n150 , n34 , n151 , n152 , n153 ,
    n154 , n35 , n155 , n36 , n156 , n37 , n157 , n38 , n158 , n159 , n160 , n161 ,
    n39 , n162 , n40 ;
  assign n42 = ~n2 ;
  assign n43 = ~n15 ;
  assign n44 = n2 & n15 ;
  assign n45 = n42 | n43 ;
  assign n46 = n2 | n15 ;
  assign n28 = n45 & n46 ;
  assign n47 = n14 & n27 ;
  assign n48 = ~n47 ;
  assign n49 = n13 & n26 ;
  assign n50 = ~n49 ;
  assign n51 = n13 | n26 ;
  assign n52 = ~n51 ;
  assign n53 = n12 & n25 ;
  assign n54 = ~n53 ;
  assign n55 = n12 | n25 ;
  assign n56 = n54 & n55 ;
  assign n57 = n11 & n24 ;
  assign n58 = ~n57 ;
  assign n59 = n10 & n23 ;
  assign n60 = ~n59 ;
  assign n61 = n10 | n23 ;
  assign n62 = ~n61 ;
  assign n63 = n60 & n61 ;
  assign n64 = n59 | n62 ;
  assign n65 = n9 & n22 ;
  assign n66 = ~n65 ;
  assign n67 = n9 | n22 ;
  assign n68 = ~n67 ;
  assign n69 = n8 & n21 ;
  assign n70 = ~n69 ;
  assign n71 = n8 | n21 ;
  assign n72 = ~n71 ;
  assign n73 = n70 & n71 ;
  assign n74 = n69 | n72 ;
  assign n75 = n7 & n20 ;
  assign n76 = ~n75 ;
  assign n77 = n6 & n19 ;
  assign n78 = ~n77 ;
  assign n79 = n6 | n19 ;
  assign n80 = ~n79 ;
  assign n81 = n78 & n79 ;
  assign n82 = n77 | n80 ;
  assign n83 = n5 & n18 ;
  assign n84 = ~n83 ;
  assign n85 = n4 & n17 ;
  assign n86 = ~n85 ;
  assign n87 = n4 | n17 ;
  assign n88 = ~n87 ;
  assign n89 = n86 & n87 ;
  assign n90 = n85 | n88 ;
  assign n91 = n3 & n16 ;
  assign n92 = ~n91 ;
  assign n93 = n3 | n16 ;
  assign n94 = ~n93 ;
  assign n95 = n92 & n93 ;
  assign n96 = n91 | n94 ;
  assign n97 = n45 | n96 ;
  assign n98 = ( n3 & n16 ) | ( n3 & n44 ) | ( n16 & n44 ) ;
  assign n99 = ~n98 ;
  assign n100 = n90 | n99 ;
  assign n101 = ( n4 & n17 ) | ( n4 & n98 ) | ( n17 & n98 ) ;
  assign n102 = ~n101 ;
  assign n103 = n5 | n18 ;
  assign n104 = ~n103 ;
  assign n105 = n84 & n103 ;
  assign n106 = n83 | n104 ;
  assign n107 = n102 | n106 ;
  assign n108 = ( n5 & n18 ) | ( n5 & n101 ) | ( n18 & n101 ) ;
  assign n109 = ~n108 ;
  assign n110 = n82 | n109 ;
  assign n111 = ( n6 & n19 ) | ( n6 & n108 ) | ( n19 & n108 ) ;
  assign n112 = ~n111 ;
  assign n113 = n7 | n20 ;
  assign n114 = ~n113 ;
  assign n115 = n76 & n113 ;
  assign n116 = n75 | n114 ;
  assign n117 = n112 | n116 ;
  assign n118 = ( n7 & n20 ) | ( n7 & n111 ) | ( n20 & n111 ) ;
  assign n119 = ~n118 ;
  assign n120 = n74 | n119 ;
  assign n121 = ( n8 & n21 ) | ( n8 & n118 ) | ( n21 & n118 ) ;
  assign n122 = ~n121 ;
  assign n123 = ( n9 & n22 ) | ( n9 & n121 ) | ( n22 & n121 ) ;
  assign n124 = ~n123 ;
  assign n125 = n64 | n124 ;
  assign n126 = ( n10 & n23 ) | ( n10 & n123 ) | ( n23 & n123 ) ;
  assign n127 = ~n126 ;
  assign n128 = n11 | n24 ;
  assign n129 = ~n128 ;
  assign n130 = n58 & n128 ;
  assign n131 = n57 | n129 ;
  assign n132 = n127 | n131 ;
  assign n133 = ( n11 & n24 ) | ( n11 & n126 ) | ( n24 & n126 ) ;
  assign n134 = n56 & n133 ;
  assign n135 = ~n134 ;
  assign n136 = ( n12 & n25 ) | ( n12 & n133 ) | ( n25 & n133 ) ;
  assign n137 = ~n136 ;
  assign n138 = ( n13 & n26 ) | ( n13 & n136 ) | ( n26 & n136 ) ;
  assign n139 = ~n138 ;
  assign n140 = n14 | n27 ;
  assign n141 = ~n140 ;
  assign n142 = n48 & n140 ;
  assign n143 = n47 | n141 ;
  assign n144 = n139 | n143 ;
  assign n41 = ( n14 & n27 ) | ( n14 & n138 ) | ( n27 & n138 ) ;
  assign n145 = n44 | n95 ;
  assign n29 = n97 & n145 ;
  assign n146 = n89 | n98 ;
  assign n30 = n100 & n146 ;
  assign n147 = n101 | n105 ;
  assign n31 = n107 & n147 ;
  assign n148 = n81 | n108 ;
  assign n32 = n110 & n148 ;
  assign n149 = n111 | n115 ;
  assign n33 = n117 & n149 ;
  assign n150 = n73 | n118 ;
  assign n34 = n120 & n150 ;
  assign n151 = n66 & n67 ;
  assign n152 = n65 | n68 ;
  assign n153 = n121 & n152 ;
  assign n154 = n122 & n151 ;
  assign n35 = n153 | n154 ;
  assign n155 = n63 | n123 ;
  assign n36 = n125 & n155 ;
  assign n156 = n126 | n130 ;
  assign n37 = n132 & n156 ;
  assign n157 = n56 | n133 ;
  assign n38 = n135 & n157 ;
  assign n158 = n50 & n51 ;
  assign n159 = n49 | n52 ;
  assign n160 = n136 & n159 ;
  assign n161 = n137 & n158 ;
  assign n39 = n160 | n161 ;
  assign n162 = n138 | n142 ;
  assign n40 = n144 & n162 ;
  assign po0 = n28 ;
  assign po1 = n29 ;
  assign po2 = n30 ;
  assign po3 = n31 ;
  assign po4 = n32 ;
  assign po5 = n33 ;
  assign po6 = n34 ;
  assign po7 = n35 ;
  assign po8 = n36 ;
  assign po9 = n37 ;
  assign po10 = n38 ;
  assign po11 = n39 ;
  assign po12 = n40 ;
  assign po13 = n41 ;
endmodule
