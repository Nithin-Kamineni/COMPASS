// converted from add1_MAJ-NOT by MILP-Scheduling/tools/to_mapsim_verilog.py
module top (
    n2 , n3 , po0 , po1 ) ;
  input n2 , n3 ;
  output po0 , po1 ;
  wire n5 , n6 , n7 , n4 ;
  assign n5 = n2 & n3 ;
  assign n6 = ~n5 ;
  assign n7 = n2 | n3 ;
  assign n4 = n6 & n7 ;
  assign po0 = n4 ;
  assign po1 = n5 ;
endmodule
