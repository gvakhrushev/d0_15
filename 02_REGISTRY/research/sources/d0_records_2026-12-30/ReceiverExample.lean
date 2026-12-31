import D0Receiver
open D0.Condensed.Exchange D0.Condensed.Exchange.Reversible
open D0.Condensed.Exchange.Port D0.Condensed.Exchange.Sensor D0.Condensed.Exchange.Timing
open D0.Condensed.Exchange.Palette D0.Condensed.Exchange.Receiver

def trials : List Paid.Program := [[],[true],[false],[true,false],[false,true],[false,false],
  [true,false,true],[true,false,true,false],[false,true,true,false,true],
  List.replicate 11 true,false :: List.replicate 10 true]

def rawTrial (price h l : ℕ) (u v : List Bool) :=
  let x := raw (⟨43,by decide⟩,finiteStream u,finiteStream v) h
  let a := scanTag h l x
  let p := proxy h l x
  let t := onGrid p
  let data := receive (quick h l) price h (requested h l) a t
  (x,a.val,grid h l,p.1.val,p.2.val,(pool (requested h l) t).length,
    data,trials.map (fun w => data.bind (fun r => Paid.run price r w)))

#eval rawTrial 1 8 7 [false,true,false] [false]
#eval rawTrial 0 8 8 [false,true,false] [false]
#eval rawTrial 3 8 5 [false,true,false] [false]
#eval rawTrial 2 6 4 [false,true,false] [false]

def bigTrial (h : ℕ) (u v : List Bool) :=
  let l := h-1
  let a := number (quick h l (finiteStream u) (finiteStream v))
  let p := samplePixel (grid h l) (grid_pos h l) false u v
  let t := onGrid p
  let k := requested h l
  let data := receive (quick h l) 1 h k a t
  (h,a.val,grid h l,p.1.val,p.2.val,(pool k t).length,(box (quick h l) k a t).length,
    data == some (h,Paid.restore h u,Paid.restore l v),
    trials.map (fun w => data.bind (fun r => Paid.run 1 r w)))

#eval bigTrial 22 (List.replicate 12 false) (List.replicate 7 false ++ [true] ++ List.replicate 6 false)
#eval bigTrial 22 [false,true,false] [false]
#eval bigTrial 22 [] []
#eval bigTrial 128 [false,true,false] [false]
