import numpy as np

### Code Exoskeleton

class ULD:

    def __init__(self, name, dimensions, weight_limit): #dimensions is a tuple
        self.name = name
        self.real_dimensions = {'x':dimensions[0], 'y':dimensions[1], 'z':dimensions[2]}
        self.dimensions = {'x':sorted(dimensions)[2], 'y':sorted(dimensions)[1], 'z':sorted(dimensions)[0]}
        self.weight_limit = weight_limit
        self.volume = self.dimensions['x']*self.dimensions['y']*self.dimensions['z']
        self.pseudo_density = self.weight_limit / self.volume
        self.packages = [] # contains packages in the format [package, [COM], [dimensions]]. We will create packages with respect to sorted dimensions, and then rotate them all in the end.
        self.remaining_weight_limit = self.weight_limit
        self.remaining_volume = self.volume
        self.priority = False #turns on if theres at least one priority package
        
    def __str__(self):
        formatted_packages = []
        for package_details in self.packages:
            lst = [str(package_details[0].name),package_details[1],package_details[2]]
            formatted_packages.append(lst)
        return(self.name+"\n"+"Real dimensions: "+str(self.real_dimensions)+"\n"+"Volume = "+str(self.volume)+"\n"+"Weight Limit = "+str(self.weight_limit)+"\n"+"Pseudo-density = "+str(self.pseudo_density)+"\n"+"Priority: "+str(self.priority)+"\n"+"Package List: "+str(formatted_packages))
    
    def drop_package(self, package, x, y, p_x, p_y, p_z, real_drop = False): #xy are the desired coordinates and px,py,pz are dimensions. real_drop = True means dropping into correct dimensions
        if real_drop: dim = self.real_dimensions.copy()
        else: dim = self.dimensions.copy()

        if not((0 <= x <= dim['x']) and (0 <= x + p_x <= dim['x']) and (0 <= y <= dim['y']) and (0 <= y + p_y <= dim['y']) and package.weight < self.remaining_weight_limit and package.volume < self.remaining_volume):
            return False
        
        highest_point = 0 # we will find the package that has the highest z that occupies x,y. package is the object
        for package_details in self.packages:
            com, axes = package_details[1], package_details[2]
            x1, x2, y1, y2, high_point = com[0] - axes[0]/2, com[0] + axes[0]/2, com[1] - axes[1]/2, com[1] + axes[1]/2, com[2] + axes[2]/2
            if (x < x2 and x + p_x > x1) and (y < y2 and y + p_y > y1):
                highest_point = max(highest_point, high_point)

        z = highest_point
        
        if not((0 <= z <= dim['z']) and (0 <= z + p_z <= dim['z'])):
            return False
        else:
            self.packages.append([package, [x + p_x/2, y + p_y/2, z + p_z/2], [p_x, p_y, p_z]])
            package.placed = True
            self.remaining_weight_limit -= package.weight
            self.remaining_volume -= package.volume
            if type(package.delay_cost) != float:
                self.priority = True
            return True
        
    def raw_drop(self, x, y, package): #also drops the package, but in a non-fixed orientation. Only good for brute packing or debugging

        a, b, c = package.dimensions['x'], package.dimensions['y'], package.dimensions['z']

        if self.drop_package(package, x, y, a, b, c):
            return True
        if self.drop_package(package, x, y, a, c, b):
            return True     
        if self.drop_package(package, x, y, b, a, c):
            return True
        if self.drop_package(package, x, y, b, c, a):
            return True
        if self.drop_package(package, x, y, c, a, b):
            return True
        if self.drop_package(package, x, y, c, b, a):
            return True
        
        return False
        
    def rotate_ULD(self):

        old_packages = self.packages.copy()

        self.empty()

        dim = self.real_dimensions.copy()
        sdim = self.dimensions.copy()

        ### rotate all coordinates wrt rotation of ULD
        
        if dim == sdim: #xyz transformation
            rotate = lambda coords : coords
            swap = lambda coords : coords
            
        if dim['x'] == sdim['y'] and dim['y'] == sdim['x'] and dim['z'] == sdim['z']: #yxz transformation
            rotate = lambda coords : [sdim['y'] - coords[1], coords[0], coords[2]]
            swap = lambda coords : [coords[1], coords[0], coords[2]]
            
        if dim['x'] == sdim['x'] and dim['y'] == sdim['z'] and dim['z'] == sdim['y']: #xzy transformation
            rotate = lambda coords : [coords[0], sdim['z'] - coords[2], coords[1]]
            swap = lambda coords : [coords[0], coords[2], coords[1]]

        if dim['x'] == sdim['z'] and dim['y'] == sdim['y'] and dim['z'] == sdim['x']: #zyx transformation
            rotate = lambda coords : [sdim['z'] - coords[2], coords[1], coords[0]]
            swap = lambda coords : [coords[2], coords[1], coords[0]]

        if dim['x'] == sdim['z'] and dim['z'] == sdim['y'] and dim['y'] == sdim['x']: #yzx transformation
            rotate = lambda coords : [coords[2], coords[0], coords[1]]
            swap = lambda coords : [coords[2], coords[0], coords[1]]
            
        if dim['x'] == sdim['y'] and dim['y'] == sdim['z'] and dim['z'] == sdim['x']: #zxy transformation
            rotate = lambda coords : [coords[1], coords[2], coords[0]]
            swap = lambda coords : [coords[1], coords[2], coords[0]]
            
        modify_package = lambda package_details : [package_details[0], rotate(package_details[1]), swap(package_details[2])]
        new_packages = list(map(modify_package, old_packages))
    
        ### now let gravity take effect

        filter_func = lambda package_details : package_details[1][2] #returns z coordinate of COM
        new_packages.sort(key = filter_func)

        for package_details in new_packages:
            package = package_details[0]
            p_x, p_y, p_z = package_details[2][0], package_details[2][1], package_details[2][2]
            com_x, com_y = package_details[1][0], package_details[1][1]
            x, y = com_x - p_x/2, com_y - p_y/2
            self.drop_package(package, x, y, p_x, p_y, p_z, True)

        self.sorted_dimensions = None #voiding this characteristic as it should not be used again

    def empty(self): # removes all packages from ULD
        for lst in self.packages:
            package = lst[0]
            package.placed = False
        self.packages.clear()
        self.remaining_weight_limit = self.weight_limit
        self.remaining_volume = self.volume
        
class Package:

    def __init__(self, name, dimensions, weight, delay_cost): #dimensions is a tuple, delay cost can be anything (non integer implies priority)
        self.name = name
        dimensions = sorted(dimensions) #since only coordinates matter, we can take x,y,z to be whatever we want within length,width,height. Nomenclature isn't important, unlike in ULDs.
        self.dimensions = {'x':dimensions[2], 'y':dimensions[1], 'z':dimensions[0]}
        self.weight = weight
        self.delay_cost = delay_cost #if this value is not a number, it is a priority package
        self.volume = self.dimensions['x']*self.dimensions['y']*self.dimensions['z']
        self.density = self.weight / self.volume
        self.placed = False #becomes True if package is placed inside a ULD
    
    def __str__(self):
        return(self.name+"\n"+str(self.dimensions)+"\n"+"Volume = "+str(self.volume)+"\n"+"Weight = "+str(self.weight)+"\n"+"Density = "+str(self.density)+"\n"+"Delay Cost = "+str(self.delay_cost)+"\n"+"Package Placed: "+str(self.placed))        
        
def collect_objects(package_text, uld_text): #takes 2 text files, one for making packages and one for ULDs. returns lists in the format ulds, priority, economy, k . This part will be replaced upon implementation of UI

    ### obtains cost of priority ULDS:
    k = int(input("Enter the cost for each ULD that bears at least one priority package: "))
            
    ### generates a list of packages as objects from a CSV file
    economy_packages = []
    priority_packages = []
                                        
    data = np.genfromtxt(package_text, delimiter = ",", dtype = str)
    for line in data:
        name = line[0]
        dimensions = (float(line[1]), float(line[2]), float(line[3]))
        weight = float(line[4])
        try:
            delay_cost = float(line[6])
        except Exception:
            delay_cost = 'Priority'
        package_object = Package(name, dimensions, weight, delay_cost)
        if type(delay_cost) != float:
            priority_packages.append(package_object)
        else:  
            economy_packages.append(package_object)

    ### generates a list of ULDs as objects from a CSV file
    ulds = []

    data = np.genfromtxt(uld_text, delimiter = ",", dtype = str)
    for line in data:
        name = line[0]
        dimensions = (float(line[1]), float(line[2]), float(line[3]))
        weight_limit = float(line[4])
        uld_object = ULD(name, dimensions, weight_limit)
        ulds.append(uld_object)

    return ulds, priority_packages, economy_packages, k

### Capacity Sort

def select_uld(list_of_ulds, priority_list): #returns best available uld, taking in the list of remaining priority packages

    uld_list = list_of_ulds.copy()
    
    if uld_list == []:
        return None
    
    if priority_list == []:
        return uld_list[0]

    priority_weight = 0
    priority_volume = 0

    for package in priority_list:
        priority_weight += package.weight
        priority_volume += package.volume

    density = priority_weight / priority_volume
    capacity = lambda uld : (uld.volume)*(uld.weight_limit)/abs(density - uld.pseudo_density)# heuristic value of a uld. Takes density into account as well as how spacious it is.

    best_cap = 0
    best_uld = uld_list[0]
    for uld in uld_list:
        cap = capacity(uld)
        if cap > best_cap:
            best_cap = cap
            best_uld = uld

    return best_uld       

### Density Grouping

def binary_search_closest(lst, n): #takes in a sorted list (ascending order) and tries to find the value closest to n in it. returns its index

    if len(lst) == 0:
        return None
    
    first_pointer = 0
    last_pointer = len(lst) - 1
    best_idx = 0
    best_score = abs(lst[best_idx] - n)
    
    while last_pointer - first_pointer > 1:
        
        middle_pointer = (last_pointer + first_pointer) // 2
        element = lst[middle_pointer]
        score = abs(element - n)

        if score < best_score:
            best_score = score
            best_idx = middle_pointer

        if element < n:
            first_pointer = middle_pointer + 1
        else:
            last_pointer = middle_pointer - 1

    elem1, elem2 = lst[first_pointer], lst[last_pointer] #checking the last two (or one) elements
    if abs(elem1 - n) < best_score:
        best_score = abs(elem1 - n)
        best_idx = first_pointer
    if abs(elem2 - n) < best_score:
        best_score = abs(elem2 - n)
        best_idx = last_pointer

    return best_idx
    
def allocate_packages(uld, list_of_packages): #takes in a single uld and a big list of packages and selects some of them for the uld so as to minimize wastage of space and weight. Also returns loss (maximum of the two losses)

    package_list = list_of_packages.copy()
    density = lambda package : package.density
    package_list.sort(key = density)
    density_list = [package.density for package in package_list]

    desired_density = uld.pseudo_density #this value will change over time
    remaining_volume = uld.volume
    remaining_weight_limit = uld.weight_limit

    selected_packages = []
    while True:
        idx = binary_search_closest(density_list, desired_density)
        if idx == None:
            break
        
        best_package = package_list[idx]
        if best_package.weight > remaining_weight_limit or best_package.volume > remaining_volume: 
            break
        
        selected_packages.append(best_package)
        package_list.pop(idx)
        density_list.pop(idx)
        remaining_volume -= best_package.volume
        remaining_weight_limit -= best_package.weight
        if remaining_volume == 0 or remaining_weight_limit == 0:
            break
        desired_density = remaining_weight_limit / remaining_volume

    return selected_packages

### Three-Dimensional Recursive Stacking

def compare_surfaces(inner_surface, outer_surface): #returns what fraction of outer surface the inner will occupy. if it does not fit, it returns None. format : (x,y)
    if inner_surface[0] > outer_surface[0] or inner_surface[1] > outer_surface[1]:
        return None

    inner_area = inner_surface[0]*inner_surface[1]
    outer_area = outer_surface[0]*outer_surface[1]

    return inner_area/outer_area
    
def three_dimensional_recursive_stacking(uld, package_list, active_surface): # 3DRS is a legendary algorithm that fills a given ULD with a given list of packages and returns the leftovers
    # note: active box is a pair of sets of coordinates. Format: ((x1,y1,z1),(x2,y2,z2)) representing what region is in consideration. At the start it is the ULD itself
    # the function prioritizes priority packages over economy
    
    packages_in_queue = package_list.copy()
    priority_list = [package for package in packages_in_queue if type(package.delay_cost)!=float]
        
    x1, y1, z1 = active_surface[0]
    x2, y2, z2 = active_surface[1]
    outer_surface = (x2-x1, y2-y1)
    orientation_preference_order = ['xyz','yzx','xzy','zxy','yzx','zyx']

    best_fit = None
    best_fit_fraction = 0

    if len(priority_list) == 0:
        lst = packages_in_queue.copy()
    else:
        lst = priority_list.copy()
        
    for package in lst:
        for order in orientation_preference_order:
            a, b, c = package.dimensions[order[0]], package.dimensions[order[1]], package.dimensions[order[2]]
            inner_surface = (a, b)
            area_fraction = compare_surfaces(inner_surface, outer_surface)

            if area_fraction == None or c > (z2 - z1) or package.weight > uld.remaining_weight_limit:
                continue
            if area_fraction > best_fit_fraction:
                best_fit = package
                best_fit_orientation = order
                best_fit_fraction = area_fraction
                break

    if best_fit == None:
        return packages_in_queue
    
    p_x = best_fit.dimensions[best_fit_orientation[0]]
    p_y = best_fit.dimensions[best_fit_orientation[1]]
    p_z = best_fit.dimensions[best_fit_orientation[2]]

    drop_successful = uld.drop_package(best_fit, x1, y1, p_x, p_y, p_z)
    if not(drop_successful):
        return packages_in_queue
    
    packages_in_queue.remove(best_fit)
    
    packages_in_queue = three_dimensional_recursive_stacking(uld, packages_in_queue, ((x1, y1, z1 + p_z), (x1 + p_x, y1 + p_y, z2))) #recursion along z
    packages_in_queue = three_dimensional_recursive_stacking(uld, packages_in_queue, ((x1, y1 + p_y, z1), (x1 + p_x, y2, z2))) #recursion along y
    packages_in_queue = three_dimensional_recursive_stacking(uld, packages_in_queue, ((x1 + p_x, y1, z1), (x2, y2, z2))) #recursion along x

    return packages_in_queue

### Brute Packing

def brute_pack(uld, package_list, precision): #attempts to fit all given packages by brute force. precision is a natural number representing how finely we want to divide the box into areas for brute packing
    # also returns leftovers

    x_steps = [((uld.dimensions['x'])*i)//precision for i in range(precision+1)]
    y_steps = [((uld.dimensions['y'])*i)//precision for i in range(precision+1)]

    leftovers = package_list.copy()
    volume = lambda package : package.volume

    flag = False
    for x in x_steps[::-1]:
        for y in y_steps[::-1]:
            for package in sorted(package_list, key = volume):
                drop_successful = uld.raw_drop(x, y, package)
                if drop_successful:
                    flag = True
                    leftovers.remove(package)
                    break
            if flag:
                break

    return leftovers

### Packing

def stack_priority_packages(ulds, priority_packages): #packs all priority packages into uld. returns last uld and all empty ulds.
    
    remaining_packages = priority_packages.copy()
    remaining_ulds = ulds.copy()

    while remaining_packages != []:

        if remaining_ulds == []:
            raise Exception("RAN OUT OF ULDS BEFORE ALL PRIORITY PACKAGES COULD BE PACKED")

        uld = select_uld(remaining_ulds, remaining_packages)

        selected_packages = allocate_packages(uld, remaining_packages)
        leftovers = three_dimensional_recursive_stacking(uld, selected_packages, ((0, 0, 0), (uld.dimensions['x'], uld.dimensions['y'], uld.dimensions['z'])))
        brute_leftovers = brute_pack(uld, leftovers, 10)
                                                                                  
        remaining_ulds.remove(uld)
        remaining_packages = [package for package in remaining_packages if not(package.placed)]

    return uld, remaining_ulds #returns last used uld, so that its empty space may be used for economy packages. and the empty ulds are returned as well
    
def transition_stacking(uld, economy_packages): #takes in a uld that has been filled with priority packages (but not completely) and fills the remaining space with economy packages. returns remaining economy packages

    selected_priority_packages = []
    for package_details in uld.packages:
        package = package_details[0]
        selected_priority_packages.append(package)
    
    wt = uld.remaining_weight_limit
    vol = uld.remaining_volume
    uld.empty()

    dimensions = (uld.real_dimensions['x'], uld.real_dimensions['y'], uld.real_dimensions['z'])
    imaginary_uld = ULD(uld.name+"i", dimensions, uld.weight_limit)
    imaginary_uld.volume = imaginary_uld.remaining_volume = vol
    imaginary_uld.weight_limit = imaginary_uld.remaining_weight_limit = wt
    imaginary_uld.pseudo_density = wt/vol
    
    selected_economy = allocate_packages(imaginary_uld, economy_packages)
    new_package_list = selected_priority_packages + selected_economy
    leftovers = three_dimensional_recursive_stacking(uld, new_package_list, ((0, 0, 0), (uld.dimensions['x'], uld.dimensions['y'], uld.dimensions['z'])))
    brute_leftovers = brute_pack(uld, leftovers, 10) #this list will solely be comprised of economy packages. however, this list is irrelevant and we will simply treat them as the rest of the economy packages.

    remaining_packages = [package for package in economy_packages if not(package.placed)]

    return remaining_packages

def stack_economy_packages(all_ulds, remaining_ulds, remaining_packages): # packs all the economy packages that it can across all ulds. returns economy packages that could not be stacked.

    while remaining_packages != [] and remaining_ulds != []:

        uld = select_uld(remaining_ulds, remaining_packages)
        selected_packages = allocate_packages(uld, remaining_packages)

        leftovers = three_dimensional_recursive_stacking(uld, selected_packages, ((0, 0, 0), (uld.dimensions['x'], uld.dimensions['y'], uld.dimensions['z'])))
        packages_left_behind = brute_pack(uld, leftovers, 10)
                                                                                      
        remaining_ulds.remove(uld)
        remaining_packages = [package for package in remaining_packages if (package not in selected_packages) or (package in packages_left_behind)]

    final_leftovers = [package for package in economy_packages if not(package.placed)]
    lost_packages = []
    for uld in all_ulds:
        packages_to_be_discarded = brute_pack(uld, final_leftovers, 10)
        lost_packages += packages_to_be_discarded

    return lost_packages

### Compiling Results

def wrap_up_code(ulds, priority_uld_cost, economy_packages): #reverts all ULDs to original position and calculates cost

    unplaced_economy_packages = [package for package in economy_packages if not(package.placed)]

    priority_uld_total_cost = 0
    
    for uld in ulds:
        uld.rotate_ULD()
        if uld.priority:
            priority_uld_total_cost += priority_uld_cost

    delay_cost_sum = 0
    for package in unplaced_economy_packages:
        delay_cost_sum += package.delay_cost

    total_cost = priority_uld_total_cost + delay_cost_sum
    return total_cost 

def print_results(ulds, cost):
       
    for uld in ulds:
        print(uld)
        print(100*uld.remaining_weight_limit/uld.weight_limit)
        print(100*uld.remaining_volume/uld.volume)
        print()
    print()
    print("Final Cost = "+str(cost))
    print()
    
def confirm_validity(ulds, priority_packages): #checks if all constraints are satisfied

    for package in priority_packages:
        if not (package.placed):
            print("NOT ALL PRIORITY PACKAGES WERE PACKED")
            print()
            return False

    for uld in ulds:
        package_list = [package_details[0] for package_details in uld.packages]
        total_package_volume = total_package_weight = 0
        for package in package_list:
            total_package_volume += package.volume
            total_package_weight += package.weight
        if total_package_weight > uld.weight_limit or total_package_volume > uld.volume:
            print("LIMITS EXCEEDED IN ONE OR MORE ULDS")
            print()
            return False

    print("All Conditions met. Now displaying final results:")
    print()
    return True
    
### Code Execution
        
ulds, priority_packages, economy_packages, priority_uld_cost = collect_objects("packages.txt", "ulds.txt")

last_priority_uld, remaining_ulds = stack_priority_packages(ulds, priority_packages)

remaining_economy_packages = transition_stacking(last_priority_uld, economy_packages)

lost_packages = stack_economy_packages(ulds, remaining_ulds, remaining_economy_packages)

solution_valid = confirm_validity(ulds, priority_packages)
if solution_valid:

    cost = wrap_up_code(ulds, priority_uld_cost, economy_packages)

    print_results(ulds, cost)


