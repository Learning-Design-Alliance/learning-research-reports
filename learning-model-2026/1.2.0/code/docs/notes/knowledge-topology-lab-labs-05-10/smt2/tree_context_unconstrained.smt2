(set-logic QF_UFBV)
(declare-const X (_ BitVec 5))
(assert (and (or (= (bvand X #b00011) #b00001) (= (bvand X #b00011) #b00010)) (or (= (bvand X #b00110) #b00010) (= (bvand X #b00110) #b00100)) (or (= (bvand X #b01100) #b00100) (= (bvand X #b01100) #b01000)) (or (= (bvand X #b11000) #b01000) (= (bvand X #b11000) #b10000))))
(check-sat)
