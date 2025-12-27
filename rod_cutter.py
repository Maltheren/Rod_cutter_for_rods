from bigtree import Node, Tree
import pandas as pd
import numpy as np
from rich.progress import Progress





class cut_optimizer:
    def __init__(self):
        self.l_margin = 0.01 #added margin for each rod
        

    def get_used(self, part: Node, parts_used: list):
        
        if(part.node_name == "root"):
            return parts_used
        else: 
            parts_used.append(part.get_attr("length"))
            part = part.parent
            return self.get_used(part, parts_used)




    def solve_plank(self, plank: float ,original_pieces: list):
        root = Node("root", cumsum=0.0)
        i = 0
        if plank < np.min(original_pieces):
            ##If the cut is not possible
            return [], np.inf #Buying a plank and not cutting anything, is infinitly wasteful
        
        #TODO prune values above x
        baddies = []
        for piece in original_pieces:
            if(piece > plank):
                baddies.append(piece)

        for bad in baddies:
            original_pieces.remove(bad)

        current_node = root
        children = []
        while(True):
            
            ##Sideways traversel
            temp_pieces = original_pieces.copy()
            used = self.get_used(current_node, [])
            if(current_node.node_name == "root"):
                if (len(current_node.children) == len(original_pieces)):
                    break
            children = current_node.children

            for rm_part in used:
                try:
                    temp_pieces.remove(rm_part)
                except:
                    print("FUCKING FUCK")
                    pass

            for rm_part in children:
                try:
                    temp_pieces.remove(rm_part.get_attr("length"))
                except:
                    print("FUCKING FUCK")
                    pass


            if(len(temp_pieces) == 0):
                current_node = current_node.parent
            
                continue
            
            new_length = temp_pieces[0]
            new_cumlength=  current_node.get_attr("cumsum") + new_length

            if(new_cumlength > plank):
                current_node = current_node.parent
                continue

            new_child = Node("{}: {:.2f}m {:.2f}".format(i, new_length, current_node.get_attr("cumsum") + new_length))
            i += 1
            new_child.set_attrs(
                {"cumsum": new_cumlength,
                "length": new_length
                })
            current_node.append(new_child)
            current_node = new_child

        tree = Tree(root)
        max_node = Node("undefined", cumsum=0.0, length=0.0)


        for node in tree.preorder_iter():
            utilization = node.get_attr("cumsum")
            if utilization > max_node.get_attr("cumsum") and utilization <= plank:
                max_node = node
        
        cuts = []
        for node in max_node.ancestors:
            if(node.node_name != "root"):
                cuts.append(node.get_attr("length"))

        cuts.insert(0, max_node.get_attr("length"))


        return  cuts , plank - max_node.get_attr("cumsum") #PLanks, waste



    def greedy_plank_chooser(self, valid_planks: list, required_cuts: list):
        """
        Poor guy who tries to fit as many cuts into each valid plank candidate and does so continously, until no cuts are left.
        
        :param valid_planks: List of possible plank lengths
        :type valid_planks: list
        :param required_cuts: the cuts you would need
        :type required_cuts: list
        """


        required_cuts_margin = [0]*len(required_cuts)
        for i, cut in enumerate(required_cuts):
            required_cuts_margin[i] = cut + self.l_margin
        final_cut = []
        final_planks = []
        while(True):
            cuts = [[]]*len(valid_planks)
            wastes = [[]]*len(valid_planks)

            for i, plank in enumerate(valid_planks):
                cuts[i],wastes[i] = self.solve_plank(plank, required_cuts_margin)
            index_best = np.argmin(wastes)
            final_cut.append(np.array(cuts[index_best]))            
            final_planks.append(valid_planks[index_best])

            
            for cut in cuts[index_best]:
                required_cuts_margin.remove(cut)
            if (len(required_cuts_margin) == 0):
                for i in range(len(final_cut)):
                    for x in range(len(final_cut[i])):
                        final_cut[i][x] = final_cut[i][x] - self.l_margin 
                break
        
        return final_cut, final_planks









if __name__ == "__main__":
    opti = cut_optimizer()
    valids = [2.4, 3.6]

    required = [0.5, 0.5, 0.5, 1.8, 1.8,1.8,1.8, 1.8,1.8,1.8, 3.0, 2.8, 3.4, 0.11, 0.11]

    cuts, planks = opti.greedy_plank_chooser(valids, required)

    print("cuts")
    print(cuts)
    print("Planks to buy:")
    print(planks)
    print("total price: {:.2f},-".format(np.sum(planks)*20.75))

