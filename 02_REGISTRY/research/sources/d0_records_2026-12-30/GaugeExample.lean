import D0Gauge
open D0.Condensed.Exchange D0.Condensed.Exchange.Reversible
open D0.Condensed.Exchange.Port D0.Condensed.Exchange.Sensor D0.Condensed.Exchange.Timing
open D0.Condensed.Exchange.Palette D0.Condensed.Exchange.Receiver D0.Condensed.Exchange.Gauge

def readNatural (h l price v : ℕ) :=
  let a := fastPacket h l v
  let signal := onGrid a.2
  let data := receive (quick h l) price h (requested h l) a.1 signal
  (h,v.log2+1,a.1.val,pixels (requested h l),a.2.1.val,a.2.2.val,
    data == some (h,Paid.restore h (sparse false h v),Paid.restore (h-price) (sparse true h v)),
    [[],[true],[false],[true,false],[false,true],[false,false],
    [true,false,true],[true,false,true,false],[false,true,true,false,true],List.replicate 11 true,
    false :: List.replicate 10 true].map (fun w => data.bind (fun d => Paid.run price d w)))

-- Beta starts with BAB. The other port starts with B. Both tails are A.
#eval readNatural 8 7 1 709713147877409659981
#eval readNatural 22 21 1 709713147877409659981
#eval readNatural 22 21 1 43
#eval readNatural 22 21 1 (raw (⟨43,by decide⟩,finiteStream (List.replicate 12 false),
  finiteStream (List.replicate 7 false ++ [true] ++ List.replicate 6 false)) 25)
#eval readNatural 128 127 1 709713147877409659981
