import D0Timing
open D0.Condensed.Exchange.Timing D0.Condensed.Exchange.Device
#eval (divisions 21, whenRead 20, size 20)
#eval gridRead 20 2 ((0,0) : Pixel 322) [(),()]
#eval gridRead 20 2 ((0,0) : Pixel 322) (List.replicate 20 ())
#eval get 20 0 (rewindReading 9 (onGrid ((240,242) : Pixel 322)))
#eval (List.range 15).map (fun j =>
  gridRead 20 0 ((240,242) : Pixel 322) (List.replicate j ()))
