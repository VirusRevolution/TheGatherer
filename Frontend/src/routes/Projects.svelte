<script>
    import { onMount }   from 'svelte';
    import { get, post } from '../lib/api.svelte';

    let projects = $state([]);
    let new_project = $state({name:'', path1:''});

    async function loadProjects(){
        const resp = await get('project');
        if (resp.ok){
            projects = await resp.json();
        } else {
            console.warn('No error handler for loadProjects'); // TODO
        }
    }

    async function saveNewProject(ev){
        const resp = await post('project/add',new_project);
        if (resp.ok){
            loadProjects()
        } else {
            console.warn('No error handler for saveNewProject'); // TODO
        }
    }

    onMount(loadProjects);
</script>

<h1>Projects</h1>

<table>
    <thead>
        <tr>
            <th>Name</th>
            <th>Paths</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>
                New project path:
                <input type="text" bind:value={new_project.name} />
            </td>
            <td>
                <input type="text" bind:value={new_project.path1} />
            </td>
            <td>
                <button onclick={saveNewProject}>save</button>
            </td>
        </tr>
        {#each projects as project}
        {#each project.paths as path,idx}
        <tr>
            {#if idx === 0}
            <td rowspan={project.paths.length}>{project.name}</td>
            {/if}
            <td>{path}</td>
            <td>
                <button>delete <span>{path}</span></button>
            </td>
        </tr>
        {/each}
        {/each}
    </tbody>
</table>