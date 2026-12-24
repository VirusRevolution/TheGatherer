<script>
    import { formDraft } from '../lib/formDraft.svelte.js';
    import DraftActions from '../components/DraftActions.svelte';
    import { onMount }   from 'svelte';
    import { drop, get, post } from '../lib/api.svelte';

    let projects = $state([]);
    let request = $state({project:'', permission:''});

    const draft = formDraft(['project-permission']);

    async function addPermission(ev){
        const resp = await post('project/permission',request);
        if (resp.ok){
            await draft.clear();
            loadProjects()
        } else {
            console.warn('No error handler for addPermission'); // TODO
        }
    }

    async function dropPermission(project,permission){
        const resp = await drop('project/permission',{project,permission});
        if (resp.ok){
            loadProjects()
        } else {
            console.warn('No error handler for loadProjects'); // TODO
        }
    }

    async function loadProjects(){
        const resp = await get('project');
        if (resp.ok){
            projects = await resp.json();
        } else {
            console.warn('No error handler for loadProjects'); // TODO
        }
    }


    onMount(loadProjects);
</script>

<style>
    table{
        border-collapse: collapse;
    }
    .first td{
        border-top: 1px solid white;
    }
</style>

<h1>Projects</h1>

<table>
    <thead>
        <tr>
            <th>Name</th>
            <th>Permissions</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
        <tr use:draft.attach>
            <td>
                <input type="text" bind:value={request.project} />
            </td>
            <td>
                <input type="text" bind:value={request.permission} />
            </td>
            <td>
                <button onclick={draft.submit(addPermission)}>add permission</button>
            </td>
        </tr>
        {#each projects as project}
        {#each project.permissions as permission,idx}
        <tr class={idx === 0 ? 'first':''}>
            {#if idx === 0}
            <td rowspan={project.permissions.length}>{project.name}</td>
            {/if}
            <td>{permission}</td>
            <td>
                <button onclick={ev => dropPermission(project.name,permission)}>delete <span>{permission}</span></button>
            </td>
        </tr>
        {/each}
        {/each}
    </tbody>
</table>
<DraftActions {draft} />