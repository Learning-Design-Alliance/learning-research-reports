(set-logic QF_UFBV)
(declare-const X (_ BitVec 5))
(assert (and (or (= X #b00000) (= X #b00001) (= X #b00010) (= X #b00011) (= X #b00101) (= X #b00111) (= X #b01011) (= X #b01111) (= X #b10111) (= X #b11111)) (or (= (bvand X #b00011) #b00001) (= (bvand X #b00011) #b00010)) (or (= (bvand X #b00110) #b00010) (= (bvand X #b00110) #b00100)) (or (= (bvand X #b01100) #b00100) (= (bvand X #b01100) #b01000)) (or (= (bvand X #b11000) #b01000) (= (bvand X #b11000) #b10000))))
(check-sat)
