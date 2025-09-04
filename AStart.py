import heapq
import copy
import os
import time
import psutil 
import glob #file pattern matching
import tracemalloc #trace memory allocation

class AStar:
    def __init__(self):
        self.count = 0
        self.start_time = 0
        self.start_memory = 0
        self.iterations_generated = 0
        self.iterations_explored = 0
    
    def read_sudoku_boards(self, folder_path):
        boards = [] 

        # get all .txt files in the folder 
        txt_files = glob.glob(os.path.join(folder_path, '*.txt'))

        for file_path in txt_files:
            try:
                with open(file_path, 'r') as file:
                    board = []
                    lines = file.readlines()
                    for line in lines:
                        # remove any whitespace and convert each character to integer 
                        line = line.strip()
                        if line: #skip empty lines 
                            row = [int(char) for char in line if char.isdigit()]
                            if len(row) == 9:
                                board.append(row)

                    if len(board) == 9:  # ensure having 9 rows 
                        boards.append((os.path.basename(file_path), board))
                    else:
                        print(f"Warning: Board in file {file_path} does not have 9 rows.")
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")

        return boards
    
    def start_search(self):
        """Start calculate the time and memory"""
        self.start_time = time.time()
        process = psutil.Process()
        self.start_memory = process.memory_info().rss

    def end_search(self):
        """stop calculate the time and memory, return calculation"""
        end_time = time.time()
        process = psutil.Process()
        end_memory = process.memory_info().rss  
        time_used = end_time - self.start_time
        memory_used = abs(end_memory - self.start_memory) / (1024*1024) # convert to MB 
        return time_used, memory_used

    """calculate the h(n) value on the sudoku board"""
    def heuristic(self, board):
        """calculate empty cells"""
        count = 0
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    count += 1
        return count

    """validate sudoku board check number placing is valid or not"""
    def validate(self, board, row, column, num):
        # check row number, check if the placing number is valid on the row 
        for i in range(9):
            if board[row][i] == num:
                return False 
        
        # check column, check if the placing number is valid on the column 
        for i in range(9):
            if board[i][column] == num:
                return False
        
        # check 3 x 3 box, check the placing number is valid on the box or not 
        # // is used for rounding to the lowest value 
        box_start_row = 3 * (row // 3) 
        box_start_column = 3 * (column // 3)
        for i in range(3):
            for j in range(3):
                if board[box_start_row + i][box_start_column + j] == num:
                    return False
        return True

    #get the possible next states on the children 
    def get_children(self, board):
        children = []
        # find first empty cell (row-major order) on the board
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0: # check if the cell is empty 
                    # try placing numbers 1-9
                    for num in range(1, 10):
                        if self.validate(board, i, j, num):
                            new_board = copy.deepcopy(board) #create a new board state of copy 
                            new_board[i][j] = num
                            children.append(new_board)
                    return children  # Return after finding the first empty cell
        return children

    """A* search algorithm for Sudoku"""
    def a_Star_Algorithm(self, initial_board):
        # start calculation process  
        self.start_search() 
        tracemalloc.start()

        #iterations counter 
        self.iterations_generated = 0
        self.iterations_explored = 0

        #initialize open set 
        open_set = []

        # set g(n) value = 0
        g_value = 0

        # set h(n) value 
        h_value = self.heuristic(initial_board)

        #combine value 
        f_value = g_value + h_value

        #push initial state to the heap
        #heap element is tuple : f_value, g_value, board
        #use counter g_value as tie-breaker to avoid comparing if f_value is equal
        heapq.heappush(open_set, (f_value, g_value, initial_board))
        self.iterations_generated += 1

        #initialize closed set 
        closed_set = set()

        while open_set:
            #pop the state with lowest f value 
            current_f_value, current_g_value, current_board = heapq.heappop(open_set)
            self.iterations_explored += 1

            #goal test : check if the puzzle solve h(n) ==0
            if self.heuristic(current_board) == 0:
                # stop the calculation and return result 
                time_used, memory_used = self.end_search()
                return current_board, time_used, memory_used #return solve board 
        
            # convert the current board to a tuple 
            board_tuple = tuple(tuple(row) for row in current_board)
            if board_tuple in closed_set:
                continue # skip the visited state 
            closed_set.add(board_tuple)

            #generate all possible next state 
            children = self.get_children(current_board)
            for child in children:
                #calculate scores 
                child_g_value = current_g_value + 1 #path cost increase 1 
                child_h_value = self.heuristic(child)
                child_f_value = child_g_value + child_h_value

                # push child to open set 
                heapq.heappush(open_set, (child_f_value, child_g_value, child))
                self.iterations_generated += 1

        # stop calculation 
        time_used, memory_used = self.end_search()
        tracemalloc.stop()

        print("No solution found")
        return None, time_used, memory_used #return None if no solution found

    def save_solution_to_file(self, solution, filename, solution_directory):
        """
        Saves the solution to a text file in the 'solutions' folder.
        Creates the folder if it does not exist and overwrites the file if it exists.
        """
        # Create solutions directory if it doesn't exist
        os.makedirs(solution_directory, exist_ok=True)
        
        # Create file path
        solution_filename = f"solution_{filename}"
        file_path = os.path.join(solution_directory, solution_filename)
        
        # Write only the solution to the file (no time/memory info)
        with open(file_path, 'w') as file:
            if solution:
                for row in solution:
                    file.write(" ".join(str(num) for num in row) + "\n")
            else:
                file.write("No solution found\n")

def main():
    #initialize a varible to start the solving process 
    AStar_solver = AStar()

    #define the paths 
    test_data_directory = os.path.join(os.path.dirname(__file__), 'TestData')
    solution_directory = os.path.join(os.path.dirname(__file__), 'solutions')

    # Create the solution directory if it doesn't exist
    os.makedirs(solution_directory, exist_ok=True)

    # read all boards from the folder 
    boards = AStar_solver.read_sudoku_boards(test_data_directory)

    if not boards:
        print("No valid Sudoku boards found in the folder.")
        return 
    
    # solve each boards 
    for filename, board in boards:
        print(f"\nSolving..... {filename}")

        #solve the board 
        solution, time_used, memory_used = AStar_solver.a_Star_Algorithm(board)

        #save the solution to the solution folder 
        AStar_solver.save_solution_to_file(solution, filename, solution_directory)

        AStar_solver.heuristic(board)

         # Print results to console
        if solution:
            print("Solution:")
            for row in solution:
                print(row)
            print(f"A* Search: {AStar_solver.iterations_explored} states expanded, {AStar_solver.iterations_generated} states generated")
            print(f"Solved {filename} in {time_used:.4f} seconds, using {memory_used:.4f} MB")
            print(f"h(n) value of initial board: {AStar_solver.heuristic(board)}")
        else:
            print(f"No solution found for {filename} in {time_used:.4f} seconds, using {memory_used:.4f} MB")

if __name__ == "__main__":
    main()
