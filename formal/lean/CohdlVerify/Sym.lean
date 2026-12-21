namespace CohdlVerify

/-- An identifier: `sym s` = the big-endian UTF-8 bytes of `s` read as a base-256
number after a `1` sentinel. Injective, and compared by the kernel's GMP-accelerated
`Nat` equality instead of byte-array string equality (≈6× faster in `decide`). -/
abbrev Sym := Nat

def sym (s : String) : Sym := s.toUTF8.foldl (fun acc b => acc * 256 + b.toNat) 1

end CohdlVerify
