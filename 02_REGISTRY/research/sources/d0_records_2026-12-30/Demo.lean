import D0Device
open D0.Condensed.Exchange.Device
#eval (List.finRange 4).map (fun i => get 4 i (0,0))
#eval get 8 2 (0,0)
#eval get 14 2 (0,0)
#eval emit 4 [true,true,true,true]
#eval respond 4 2 (0,0) [(),()]
#eval respond 4 2 (0,0) [(),(),(),()]
