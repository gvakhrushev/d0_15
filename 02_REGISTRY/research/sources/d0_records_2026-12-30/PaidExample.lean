import D0Paid
open D0.Condensed.Exchange D0.Condensed.Exchange.Reversible
open D0.Condensed.Exchange.Port D0.Condensed.Exchange.Sensor D0.Condensed.Exchange.Paid

def demoReplay (price h : ℕ) (u v : List Bool) :=
  let x := raw (⟨43,by decide⟩,finiteStream u,finiteStream v) h
  let i := encode price h x
  (x,size price h,i.val,packet price h i,
    [[],[true],[false],[true,false],[false,true],[false,false],
      [true,false,true],[true,false,true,false],[false,true,true,false,true]].map (get price h i))

#eval demoReplay 1 8 [false,true,false] [false]
#eval demoReplay 0 8 [false,true,false] [false]
#eval demoReplay 8 8 [false,true,false] [false]

def demoTape (wrong : Bool) (price H n : ℕ) (q : Key n) : Tape :=
  let s := (setup n q).2.1
  let t := (setup n q).2.2
  let readAt (h : ℕ) := packet price h (label price h s t)
  { low := fun c => run price (readAt (min H (fee price s c))) [c]
    high := fun c => run price (readAt (fee price s c + 1)) [c]
    films := if wrong && q.1.val == 97 then [] else
      forms.map (fun p => movie price (readAt H) (p ++ List.replicate H true)) }

#eval inspect 1 2 2 (demoTape false 1 2 2)
#eval inspect 1 2 2 (demoTape true 1 2 2)

def sampleTape (wrong : Bool) (price H : ℕ) (i : Fin (size price H)) : Tape :=
  let s := (initial price H i).2.1
  let t := (initial price H i).2.2
  let readAt (h : ℕ) := packet price h (label price h s t)
  { low := fun c => run price (readAt (min H (fee price s c))) [c]
    high := fun c => run price (readAt (fee price s c + 1)) [c]
    films := if wrong && i.val == 1449 then [] else
      forms.map (fun p => movie price (readAt H) (p ++ List.replicate H true)) }

#eval verify 1 8 (sampleTape false 1 8)
#eval verify 1 8 (sampleTape true 1 8)
