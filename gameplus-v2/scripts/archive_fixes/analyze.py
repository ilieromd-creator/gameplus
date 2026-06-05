import os
import ast
import re

def check_login_required():
    print("--- Checking for missing @login_required ---")
    issues = []
    for root, _, files in os.walk('app'):
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    try:
                        tree = ast.parse(content)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.FunctionDef):
                                is_route = any(
                                    isinstance(d, ast.Call) and getattr(d.func, 'attr', '') == 'route'
                                    for d in node.decorator_list
                                )
                                has_login_required = any(
                                    isinstance(d, ast.Name) and d.id == 'login_required'
                                    for d in node.decorator_list
                                )
                                
                                if is_route and not has_login_required:
                                    # Check if current_user is used inside the function
                                    func_code = ast.unparse(node)
                                    if 'current_user.id' in func_code or 'current_user.username' in func_code:
                                        # It might be guarded by current_user.is_authenticated, let's check
                                        if 'current_user.is_authenticated' not in func_code:
                                            issues.append(f"{path}: {node.name} uses current_user without @login_required")
                    except Exception as e:
                        pass
    if not issues:
        print("OK")
    else:
        for i in issues: print(i)

def check_db_commit():
    print("\n--- Checking for missing db.session.commit() ---")
    issues = []
    for root, _, files in os.walk('app'):
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    for i, line in enumerate(lines):
                        if 'db.session.add(' in line or 'db.session.delete(' in line:
                            # look ahead 10 lines for commit
                            found = False
                            for j in range(i, min(i+15, len(lines))):
                                if 'db.session.commit(' in lines[j] or 'db.session.flush(' in lines[j]:
                                    found = True
                                    break
                            if not found:
                                issues.append(f"{path}:{i+1} possible missing commit after db.session.add/delete")
    if not issues:
        print("OK")
    else:
        for i in issues: print(i)

if __name__ == '__main__':
    check_login_required()
    check_db_commit()
