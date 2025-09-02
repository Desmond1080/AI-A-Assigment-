import heapq
import copy 

"""calculate the h(n) value on the sudoku board"""
def heuristic(board):
    """calculate empty cells"""
    count = 0
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                count += 1

    return count

"""validate sudoku board check number placing is valid or not"""
def validate(board, row, column, num):
    # check row number 
    for i in range(9):
        if board[row][i] == num:
            return False 
        
    # check column 
    for i in range(9):
        if board[i][column] == num:
            return False
        
    # check 3 x 3 box 
    # // is used for rounding to the lowest value 
    box_start_row = 3 * (row // 3)
    box_start_column = 3 * (column // 3)
    for i in range(3):
        for j in range(3):
            if board[box_start_row + i][box_start_column + j] == num:
                return False
    return True

"""
def propagate_constraints(board):
    
    Repeatedly fills in cells that have only one possible value.
    Returns None if an contradiction is found (a cell with 0 options).
    
    progress = True
    while progress:
        progress = False
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    valid_nums = []
                    for num in range(1, 10):
                        if validate(board, i, j, num):
                            valid_nums.append(num)
                    # Check for contradiction first!
                    if len(valid_nums) == 0:
                        return None  # This board is invalid
                    if len(valid_nums) == 1:
                        board[i][j] = valid_nums[0]
                        progress = True
    return board


def get_children(board):
    print("=== GET_CHILDREN CALLED ===")
    # Print the board state we're about to process
    for i in range(9):
        print(board[i])
    print("---")

    1. First, propagate constraints to fill in all naked singles.
    new_board = copy.deepcopy(board)
    new_board = propagate_constraints(new_board) # This simplifies the board in-place

    if new_board is None:
        print("Propagation found contradiction, pruning.")
        return []

    print("Board after propagation:")
    for i in range(9):
        print(new_board[i])
    print("---")

    if heuristic(new_board) == 0:
        print("Propagation solved the board!")
        return []

    2. Then, find the MRV cell from the simplified board.
    min_options = float('inf')
    mrv_row, mrv_col = -1, -1
    options_list = []

    for i in range(9):
        for j in range(9):
            if new_board[i][j] == 0:
                valid_nums = []
                for num in range(1, 10):
                    if validate(new_board, i, j, num):
                        valid_nums.append(num)
                if len(valid_nums) == 0:
                    print(f"Contradiction at cell ({i},{j}), no valid numbers.")
                    return []
                num_options = len(valid_nums)
                if num_options < min_options:
                    min_options = num_options
                    mrv_row, mrv_col = i, j
                    options_list = valid_nums

    print(f"MRV cell found at ({mrv_row},{mrv_col}) with options: {options_list}")
    
    3. Generate children by guessing for the MRV cell.
    children = []
    if mrv_row != -1:
        for num in options_list:
            child_board = copy.deepcopy(new_board)
            child_board[mrv_row][mrv_col] = num
            children.append(child_board)
    
    print(f"Generated {len(children)} children.")
    print("========================")
    return children
"""

# OLD get_children (without MRV)
def get_children(board):
    children = []
    # find first empty cell (row-major order)
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                # try placing numbers 1-9
                for num in range(1, 10):
                    if validate(board, i, j, num):
                        new_board = copy.deepcopy(board)
                        new_board[i][j] = num
                        children.append(new_board)
                return children  # Return after finding the first empty cell
    return children

"""A* search algorithm for Sudoku"""
def a_Star_Algorithm(initial_board):
    #initialize open set 
    open_set = []

    # set g(n) value = 0
    g_value = 0

    # set h(n) value 
    h_value = heuristic(initial_board)

    #combine value 
    f_value = g_value + h_value

    #push initial state to the heap
    #heap element is tuple : f_value, g_value, board
    #use counter g_value as tie-breaker to avoid comparing if f_value is equal
    heapq.heappush(open_set, (f_value, g_value, initial_board))

    #initialize closed set 
    closed_set = set()

    while open_set:
        print(f"Open Set: {len(open_set)}, Closed Set: {len(closed_set)}") # Add this line
        #pop the state with lowest f value 
        current_f_value, current_g_value, current_board = heapq.heappop(open_set)

        #goal test : check if the puzzle solve h(n) ==0
        if heuristic(current_board) == 0:
            return current_board #return solve board 
        
        # convert the current board to a tuple 
        board_tuple = tuple(tuple(row) for row in current_board)
        if board_tuple in closed_set:
            continue # skip the visited state 
        closed_set.add(board_tuple)

        #generate all possible next state 
        children = get_children(current_board)
        for child in children:
            #calculate scores 
            child_g_value = current_g_value + 1 #path cost increase 1 
            child_h_value = heuristic(child)
            child_f_value = child_g_value + child_h_value

            # push child to open set 
            heapq.heappush(open_set, (child_f_value, child_g_value, child))

    print("No solution found")
    return None #return None if no solution found

# test case 1
initial_board = [
    [0, 0, 0, 2, 6, 0, 7, 0, 1],
    [6, 8, 0, 0, 7, 0, 0, 9, 0],
    [1, 9, 0, 0, 0, 4, 5, 0, 0],
    [8, 2, 0, 1, 0, 0, 0, 4, 0],
    [0, 0, 4, 6, 0, 2, 9, 0, 0],
    [0, 5, 0, 0, 0, 3, 0, 2, 8],
    [0, 0, 9, 3, 0, 0, 0, 7, 4],
    [0, 4, 0, 0, 5, 0, 0, 3, 6],
    [7, 0, 3, 0, 1, 8, 0, 0, 0]
]

# test case 6
initial_board_2 = [
    [0, 2, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 6, 0, 0, 0, 0, 3],
    [0, 7, 4, 0, 8, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 3, 0, 0, 2],
    [0, 8, 0, 0, 4, 0, 0, 1, 0],
    [6, 0, 0, 5, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 7, 8, 0],
    [5, 0, 0, 0, 0, 9, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 4, 0]
]


solution = a_Star_Algorithm(initial_board)

if solution:
    for row in solution:
        print(row)
else:
    print("No solution found")