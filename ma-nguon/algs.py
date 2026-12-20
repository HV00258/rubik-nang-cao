PLL = [
 ("Aa", "Góc", "x R' U R' D2 R U' R' D2 R2 x'"),
 ("Ab", "Góc", "x R2 D2 R U R' D2 R U' R x'"),
 ("E",  "Góc", "x' L' U L D' L' U' L D L' U' L D' L' U L D x"),
 ("H",  "Cạnh", "M2 U M2 U2 M2 U M2"),
 ("Ua", "Cạnh", "M2 U M U2 M' U M2"),
 ("Ub", "Cạnh", "M2 U' M U2 M' U' M2"),
 ("Z",  "Cạnh", "M' U M2 U M2 U M' U2 M2"),
 ("T",  "Kề", "R U R' U' R' F R2 U' R' U' R U R' F'"),
 ("F",  "Kề", "R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R"),
 ("Ja", "Kề", "x R2 F R F' R U2 r' U r U2 x'"),
 ("Jb", "Kề", "R U R' F' R U R' U' R' F R2 U' R'"),
 ("Ra", "Kề", "R U' R' U' R U R D R' U' R D' R' U2 R'"),
 ("Rb", "Kề", "R2 F R U R U' R' F' R U2 R' U2 R"),
 ("Ga", "G", "R2 U R' U R' U' R U' R2 U' D R' U R D'"),
 ("Gb", "G", "R' U' R U D' R2 U R' U R U' R U' R2 D"),
 ("Gc", "G", "R2 U' R U' R U R' U R2 U D' R U' R' D"),
 ("Gd", "G", "R U R' U' D R2 U' R U' R' U R' U R2 D'"),
 ("Y",  "Chéo", "F R U' R' U' R U R' F' R U R' U' R' F R F'"),
 ("V",  "Chéo", "R' U R' U' y R' F' R2 U' R' U R' F R F"),
 ("Na", "Chéo", "R U R' U R U R' F' R U R' U' R' F R2 U' R' U2 R U' R'"),
 ("Nb", "Chéo", "R' U R U' R' F' U' F R U R' F R' F' R U' R"),
]

OLL_GROUPS = {
 'Chấm (không cạnh nào đúng)': [1, 2, 3, 4, 17, 18, 19, 20],
 'Dấu cộng (cạnh đã đúng)': [21, 22, 23, 24, 25, 26, 27],
 'Bốn góc đã đúng': [28, 57],
 'Hình vuông': [5, 6],
 'Tia chớp': [7, 8, 11, 12, 39, 40],
 'Con cá': [9, 10, 35, 37],
 'Mã (knight move)': [13, 14, 15, 16],
 'Khó (awkward)': [29, 30, 41, 42],
 'Chữ P': [31, 32, 43, 44],
 'Chữ T': [33, 45],
 'Chữ C': [34, 46],
 'Chữ W': [36, 38],
 'Chữ L nhỏ': [47, 48, 49, 50, 53, 54],
 'Đường thẳng (chữ I)': [51, 52, 55, 56],
}

OLL = {
 1: "R U2 R2 F R F' U2 R' F R F'",
 2: "F R U R' U' F' f R U R' U' f'",
 3: "f R U R' U' f' U' F R U R' U' F'",
 4: "f R U R' U' f' U F R U R' U' F'",
 5: "r' U2 R U R' U r",
 6: "r U2 R' U' R U' r'",
 7: "r U R' U R U2 r'",
 8: "l' U' L U' L' U2 l",
 9: "R U R' U' R' F R2 U R' U' F'",
 10: "R U R' U R' F R F' R U2 R'",
 11: "r U R' U R' F R F' R U2 r'",
 12: "M' R' U' R U' R' U2 R U' R r'",
 13: "F U R U' R2 F' R U R U' R'",
 14: "R' F R U R' F' R F U' F'",
 15: "r' U' r R' U' R U r' U r",
 16: "r U r' R U R' U' r U' r'",
 17: "F R' F' R2 r' U R U' R' U' M'",
 18: "r U R' U R U2 r2 U' R U' R' U2 r",
 19: "r' R U R U R' U' M' R' F R F'",
 20: "r U R' U' M2 U R U' R' U' M'",
 21: "R U2 R' U' R U R' U' R U' R'",
 22: "R U2 R2 U' R2 U' R2 U2 R",
 23: "R2 D' R U2 R' D R U2 R",
 24: "r U R' U' r' F R F'",
 25: "F' r U R' U' r' F R",
 26: "R U2 R' U' R U' R'",
 27: "R U R' U R U2 R'",
 28: "r U R' U' r' R U R U' R'",
 29: "R U R' U' R U' R' F' U' F R U R'",
 30: "F R' F R2 U' R' U' R U R' F2",
 31: "R' U' F U R U' R' F' R",
 32: "L U F' U' L' U L F L'",
 33: "R U R' U' R' F R F'",
 34: "R U R2 U' R' F R U R U' F'",
 35: "R U2 R2 F R F' R U2 R'",
 36: "L' U' L U' L' U L U L F' L' F",
 37: "F R' F' R U R U' R'",
 38: "R U R' U R U' R' U' R' F R F'",
 39: "L F' L' U' L U F U' L'",
 40: "R' F R U R' U' F' U R",
 41: "R U R' U R U2 R' F R U R' U' F'",
 42: "R' U' R U' R' U2 R F R U R' U' F'",
 43: "F' U' L' U L F",
 44: "F U R U' R' F'",
 45: "F R U R' U' F'",
 46: "R' U' R' F R F' U R",
 47: "R' U' R' F R F' R' F R F' U R",
 48: "F R U R' U' R U R' U' F'",
 49: "r U' r2 U r2 U r2 U' r",
 50: "r' U r2 U' r2 U' r2 U r'",
 51: "F U R U' R' U R U' R' F'",
 52: "R U R' U R U' B U' B' R'",
 53: "r' U' R U' R' U R U' R' U2 r",
 54: "r U R' U R U' R' U R U2 r'",
 55: "R' F R U R U' R2 F' R2 U' R' U R U R'",
 56: "r' U' r U' R' U R U' R' U R r' U r",
 57: "R U R' U' M' U R U' r'",
}

F2L_CANDIDATES = """
U R U' R'
U' F' U F
F' U' F
R U R'
U' R U R' U2 R U' R'
U F' U' F U2 F' U F
U' R U2 R' U2 R U' R'
U F' U2 F U2 F' U F
U' R U' R' U F' U' F
U' R U R' U R U R'
U' R U2 R' U F' U' F
R U' R' U R U' R' U2 R U' R'
U F' U F U' F' U' F
U' R U' R' U R U R'
R' D' R U' R' D R U R U' R'
R U' R' U2 F' U' F
R U2 R' U' R U R'
F' U2 F U F' U' F
U R U2 R' U R U' R'
U' F' U2 F U' F' U F
U2 R U R' U R U' R'
r U' r' U2 r U r'
U R U' R' U' R U' R' U R U' R'
F U R U' R' F' R U' R'
U' R' F R F' R U R'
U R U' R' U' F' U F
R U' R' U R U' R'
R U R' U' F R' F' R
R' F R F' R U' R' U R U' R' U2 R U' R'
R U R' U' R U R'
R U' R' U' R U R' U2 R U' R'
R U R' U' R U R' U' R U R'
U' R U' R' U2 R U' R'
U R U R' U2 R U R'
U2 R U' R' U' F' U' F
U2 R' F R F' U2 R U R'
R2 U2 F R2 F' U2 R' U R'
R U' R' U R U2 R' U R U' R'
R U R' U2 R U' R' U R U R'
U' R U R' U F' U' F
U F' U' F U' R U R'
U' F' U F U R U R'
U R U R' U' F' U F
U2 R U R' U F' U' F
U2 F' U' F U' R U R'
R U R' U' R U R' U' R U R' U'
F' U F U' F' U F
F' U' F U F' U' F
R U2 R' U R U' R'
F' U2 F U' F' U F
U R U' R' U F' U' F
U' F' U F U' R U' R'
R U' R' F' U F
F' U F R U R'
F' U' F U R U' R'
R U R' U' F' U F
U F R' F' R
U' R' F R F'
R U R' U2 R U R' U' R U R'
F' U' F U2 F' U' F U F' U' F
R U' R' U' R U R' U' R U2 R'
U' R U R' U F' U F U' F' U' F
U R U' R' U' R U2 R' U2 R U' R'
U' F' U F U F' U2 F U2 F' U F
R U2 R' U' R U2 R' U F' U' F
F' U2 F U F' U2 F U' R U R'
U2 R U R' U R U' R'
U2 F' U' F U' F' U F
U' R U' R' U R U' R' U2 R U' R'
U F' U F U' F' U F U2 F' U F
R U' R' U R U R' U2 R U R'
U R U2 R' U R U' R'
U' F' U2 F U' F' U F
U R U2 R2 F R F'
U' F' U2 F2 R' F' R
R U2 R' U' R U R'
U R U2 R' U2 R U' R'
U' F' U2 F U2 F' U F
U2 R U' R' U' R U R'
U2 F' U F U F' U' F
R U R' U2 R U R' U' R U R'
U' R U' R' U2 R U' R'
U F' U F U2 F' U F
U R U' R' U2 R U' R'
U' F' U F U2 F' U F
R U' R' U2 R U R'
F' U F U2 F' U' F
U R U2 R' U' R U R'
U' F' U2 F U F' U' F
U' R U R' U2 R U' R'
U F' U' F U2 F' U F
U R U R' U2 R U R'
U' F' U' F U2 F' U' F
"""
F2L_CANDIDATES += """
R U' R' r U' r' U2 r U r'
R U2 R' U2 R U' R' U2 F' U' F
F' U F R U' R' U2 R U R'
R U' R' U' R U' R' U F' U' F
"""
