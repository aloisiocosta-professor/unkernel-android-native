"""Validate ownership and task/release dependency DAG from the versioned plan."""
import re


class PlanError(ValueError):
    pass


def issue_number(value):
    if type(value) is not int or value < 1:
        raise PlanError('Issue number must be a positive integer')
    return value


def build_graph(index, original_dependencies):
    """Return a stable topological order; phase prerequisites apply to all tasks.

    This is an offline plan, not a live GitHub status snapshot. A topological
    frontier is not authorization to implement, release or close an issue.
    """
    try:
        phases, tasks = index['phases'], index['tasks']
        root = issue_number(index['root']['number'])
        if not phases or not tasks:
            raise PlanError('Empty plan')
        versions, parents, nodes, existing = {}, set(), {}, set()
        for position, phase in enumerate(phases):
            version, parent = phase['version'], issue_number(phase['issue'])
            if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version):
                raise PlanError('Invalid SemVer')
            if version in versions or parent in parents or parent == root:
                raise PlanError('Duplicate release or root collision')
            if not phase['children'] or phase['scope'] not in ('required', 'conditional'):
                raise PlanError('Invalid release scope/children')
            versions[version] = (position, phase)
            parents.add(parent)
            phase_children = set()
            for child in phase['children']:
                number = issue_number(child['number'])
                if number in nodes or number == root:
                    raise PlanError('Duplicate task ownership or root collision')
                phase_children.add(number)
                nodes[number] = {'issue': number, 'version': version,
                                 'title': child['title'], 'dependencies': set()}
            for number in phase['existing']:
                issue_number(number)
                if number not in phase_children or number in existing:
                    raise PlanError('Invalid original task ownership')
                existing.add(number)
        if parents & nodes.keys():
            raise PlanError('Release also used as task')
        if set(original_dependencies) != {str(n) for n in existing}:
            raise PlanError('Original dependencies do not match original tasks')
        by_key, by_number = {}, set()
        for task in tasks:
            number, key = issue_number(task['number']), task['key']
            if key in by_key or number in by_number or number in existing:
                raise PlanError('Duplicate task definition')
            if number not in nodes or nodes[number]['version'] != task['version']:
                raise PlanError('Orphan or wrong-version task')
            if not task['features'] or not task['tests'] or not task['source'].startswith('https://github.com/'):
                raise PlanError('Missing requirements, tests or source')
            by_key[key] = number
            by_number.add(number)
        if by_number | existing != nodes.keys():
            raise PlanError('Task without definition')
        for task in tasks:
            for dependency in task['depends']:
                if dependency.startswith('#'):
                    number = issue_number(int(dependency[1:]))
                else:
                    number = by_key[dependency]
                nodes[task['number']]['dependencies'].add(number)
        for number, dependencies in original_dependencies.items():
            nodes[int(number)]['dependencies'].update(issue_number(n) for n in dependencies)
        for node in nodes.values():
            position, phase = versions[node['version']]
            for dependency_version in phase['depends']:
                dependency_position, dependency_phase = versions[dependency_version]
                if dependency_position >= position:
                    raise PlanError('Release depends on itself or a future release')
                node['dependencies'].update(c['number'] for c in dependency_phase['children'])
            for dependency in node['dependencies']:
                if dependency not in nodes:
                    raise PlanError('Unknown dependency')
                if versions[nodes[dependency]['version']][0] > position:
                    raise PlanError('Task depends on future release')
        ordered, active, done = [], set(), set()

        def visit(number):
            if number in active:
                raise PlanError('Dependency cycle')
            if number in done:
                return
            active.add(number)
            for dependency in sorted(nodes[number]['dependencies']):
                visit(dependency)
            active.remove(number)
            done.add(number)
            ordered.append(number)

        for number in sorted(nodes):
            visit(number)
        return {
            'schema_version': 1, 'kind': 'offline-plan-graph',
            'live_issue_states_verified': False, 'release_authorized': False,
            'root_issue': root, 'release_count': len(phases),
            'task_count': len(nodes), 'topological_order': ordered,
            'dependency_frontier': [n for n in ordered if not nodes[n]['dependencies']],
            'tasks': [dict(nodes[n], dependencies=sorted(nodes[n]['dependencies']),
                           acceptance='not_verified') for n in ordered],
        }
    except (KeyError, TypeError, AttributeError, RecursionError, ValueError) as exc:
        if isinstance(exc, PlanError):
            raise
        raise PlanError('Malformed or incomplete plan') from exc
