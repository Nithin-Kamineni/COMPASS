// converted from adder_5bit by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 , po0 ,
    po1 , po2 , po3 , po4 , po5 ) ;
  input n2 , n3 , n4 , n5 , n6 , n7 , n8 , n9 , n10 , n11 , n12 ;
  output po0 , po1 , po2 , po3 , po4 , po5 ;
  wire n19 , n20 , n21 , n22 , n23 , n24 , n25 , n26 , n27 , n28 , n29 , n30 ,
    n31 , n32 , n33 , n34 , n35 , n36 , n37 , n38 , n39 , n40 , t0 , n41 ,
    n42 , n43 , t1 , n44 , n45 , t2 , n46 , t3 , n47 , t4 , n48 , n49 ,
    n18 , n50 , n51 , n13 , n52 , t5 , n53 , n14 , n54 , t6 , n55 , n15 ,
    n56 , t7 , n57 , n58 , t8 , n59 , n16 , n60 , n61 , n17 ;
  assign n19 = ~n7 ;
  assign n20 = ~n12 ;
  assign n21 = ~n20 & ~n19 ;
  assign n22 = ~n12 & ~n7 ;
  assign n23 = ~n22 & ~n21 ;
  assign n24 = ~n23 ;
  assign n25 = ~n11 & ~n6 ;
  assign n26 = ~n6 ;
  assign n27 = ~n11 ;
  assign n28 = ~n27 & ~n26 ;
  assign n29 = ~n5 ;
  assign n30 = ~n10 ;
  assign n31 = ~n30 & ~n29 ;
  assign n32 = ~n10 & ~n5 ;
  assign n33 = ~n4 ;
  assign n34 = ~n9 ;
  assign n35 = ~n34 & ~n33 ;
  assign n36 = ~n3 ;
  assign n37 = ~n8 ;
  assign n38 = ~n37 & ~n36 ;
  assign n39 = ~n2 ;
  assign n40 = ~n8 & ~n3 ;
  assign t0 = ~n40 & ~n38 ;
  assign n41 = t0 & ~n39 ;
  assign n42 = ~n41 & ~n38 ;
  assign n43 = ~n9 & ~n4 ;
  assign t1 = ~n43 & ~n42 ;
  assign n44 = t1 & ~n35 ;
  assign n45 = ~n44 & ~n35 ;
  assign t2 = ~n45 & ~n32 ;
  assign n46 = t2 & ~n31 ;
  assign t3 = ~n46 & ~n31 ;
  assign n47 = t3 & ~n28 ;
  assign t4 = ~n47 & ~n25 ;
  assign n48 = t4 & ~n24 ;
  assign n49 = ~n48 & ~n21 ;
  assign n18 = ~n49 ;
  assign n50 = ~n40 & ~n38 ;
  assign n51 = ~n50 & ~n2 ;
  assign n13 = ~n51 & ~n41 ;
  assign n52 = ~n43 & ~n35 ;
  assign t5 = ~n52 & ~n41 ;
  assign n53 = t5 & ~n38 ;
  assign n14 = ~n53 & ~n44 ;
  assign n54 = ~n32 & ~n31 ;
  assign t6 = ~n44 & ~n35 ;
  assign n55 = t6 & ~n54 ;
  assign n15 = ~n55 & ~n46 ;
  assign n56 = ~n25 & ~n28 ;
  assign t7 = ~n56 & ~n46 ;
  assign n57 = t7 & ~n31 ;
  assign n58 = ~n46 & ~n31 ;
  assign t8 = ~n58 & ~n25 ;
  assign n59 = t8 & ~n28 ;
  assign n16 = ~n59 & ~n57 ;
  assign n60 = ~n47 & ~n25 ;
  assign n61 = ~n60 & ~n23 ;
  assign n17 = ~n61 & ~n48 ;
  assign po0 = n13 ;
  assign po1 = n14 ;
  assign po2 = n15 ;
  assign po3 = n16 ;
  assign po4 = n17 ;
  assign po5 = n18 ;
endmodule
