import D0Port
open D0.Condensed.Exchange D0.Condensed.Exchange.Reversible
open D0.Condensed.Exchange.Port D0.Condensed.Exchange.Sensor D0.Condensed.Exchange.Timing

def frameValue (i : ℕ) (u v : List Bool) : ℕ :=
  raw (⟨43, by decide⟩, finiteStream u, finiteStream v) i

def sendExample (h : ℕ) (hh : 4 ≤ h) (phase : Bool) (x y : ℕ) :=
  let tag := give h x
  let pixel := gauge h hh phase y
  (x,y,tag,bins h,pixel,(List.range (h+1)).map (fun j =>
    gridRead h tag pixel (List.replicate j ())))

-- B A B A... / B A... . Tick 1 is inside B. Tick 3 has completed B and A.
#eval sendExample 5 (by decide) true
  (frameValue 5 [false,true,false] [false])
  (frameValue (lengthAt 5) [false,true,false] [false])
#eval sendExample 8 (by decide) false
  (frameValue 8 [false,true,false] [false])
  (frameValue (lengthAt 8) [false] [true,false,false])
