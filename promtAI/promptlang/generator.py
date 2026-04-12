class CodeGenerator:
    def __init__(self, ir_blueprint: dict):
        self.ir = ir_blueprint
        
    def generate(self) -> str:
        """
        Transforms the intermediate representation into a highly structured
        string prompt output ready to be used with an LLM.
        """
        sections = []
        
        sections.append("### SYSTEM INSTRUCTIONS ###")
        sections.append("Please rigorously follow the specifications outlined below.")
        sections.append("")
        
        if 'persona' in self.ir:
            sections.append("--- ROLE & IDENTIY ---")
            sections.append(self.ir['persona'])
            sections.append("")
            
        if 'context' in self.ir:
            sections.append("--- BACKGROUND CONTEXT ---")
            sections.append(self.ir['context'])
            sections.append("")
            
        if 'task' in self.ir:
            sections.append("--- CORE TASK ---")
            sections.append(self.ir['task'])
            sections.append("")
            
        if 'constraint' in self.ir:
            sections.append("--- CONSTRAINTS & LIMITATIONS ---")
            sections.append(self.ir['constraint'])
            sections.append("")
            
        if 'output' in self.ir:
            sections.append("--- OUTPUT FORMAT ---")
            sections.append(self.ir['output'])
            sections.append("")
            
        return "\n".join(sections)
