<script>
    import { onMount }   from 'svelte';
    import { get, post } from '../lib/api.svelte';
    import { user }      from '../lib/user.svelte';

    import Aliquots from '../components/Aliquots.svelte';
    import Autocomplete from '../components/autocomplete/Input.svelte';
    import UserDisplay from '../components/UserDisplay.svelte';
    import UserSelector from '../components/autocomplete/UserSelector.svelte';

    let batches = $state([]);
    let selected_batch = $state(null);

    let new_batch = $state({
        id : "",
        virus : "",
        responsible_person : ""
    })

    let disabled = $derived(!new_batch.id || !new_batch.virus | !new_batch.responsible_person);

    function commit(user){
        new_batch.responsible_person = user.email;
    }

    async function createBatch(ev){
        const resp = await post('batch', new_batch);
        if (resp.ok) batches.push(await resp.json());
        // TODO: error handling
    }

    async function getVirs(key){
        console.log(key);
        const resp = await get(`batch/virus/${key}`);
        if (resp.ok) return await resp.json();
        return [];
    }

    async function loadBatches(){
        const resp = await get('batch');
        if (resp.ok){
            batches = await resp.json();
        } else console.error('No error handler for loadBatches(…)'); // TODO
    }

	function selectBatch(batch){
	    selected_batch = batch.id;
	}
    onMount(loadBatches);
</script>

<h1>Batches</h1>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Virus</th>
            <th>Responsible person</th>
            <th>Created at</th>
        </tr>
    </thead>
    <tbody>
    {#if user.is_admin }
    <tr>
        <td>
            <input type="text" bind:value={new_batch.id} />
        </td>
        <td>
            <Autocomplete bind:value={new_batch.virus} editable={true} getProposals={getVirs} />
        </td>
        <td>
            <UserSelector {commit} />
        </td>
        <td>
            <button onclick={createBatch} {disabled}>create new batch</button>
        </td>
    </tr>
    {/if}
    {#each batches as batch(batch.id)}
        <tr onclick={ev => selectBatch(batch)}>
            <td>{batch.id}</td>
            <td>{batch.virus}</td>
            <td>
                <UserDisplay id={batch.responsible_person} />
            </td>
            <td>{batch.creation_time.replace('T', ' ')}</td>
        </tr>
        {#if selected_batch == batch.id}
        <tr>
            <td colspan="4">
                <Aliquots {batch} />
            </td>
        </tr>
        {/if}
    {/each}
    </tbody>
</table>

<!-- <pre style="text-align: left">new batch:<code>{JSON.stringify(new_batch,null,2)}</code></pre><!-- -->