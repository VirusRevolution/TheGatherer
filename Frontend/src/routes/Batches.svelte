<script>
    import { onMount }   from 'svelte';
    import { get, post } from '../lib/api.svelte';
    import { user }      from '../lib/user.svelte';

    import Aliquots     from '../components/Aliquots.svelte';
    import Autocomplete from '../components/autocomplete/Input.svelte';
    import AutoForm     from '../components/AutoForm.svelte';
    import BatchDisplay from '../components/BatchDisplay.svelte';
    import Overlay      from '../components/Overlay.svelte';
    import UserDisplay  from '../components/UserDisplay.svelte';
    import UserSelector from '../components/autocomplete/UserSelector.svelte';

    let batches = $state([]);
    let show_batch_form = $state(false);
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

	function overlayClosed(ev){
		show_batch_form = false;
	}

    async function loadBatches(){
        const resp = await get('batch');
        if (resp.ok){
            batches = await resp.json();
        } else console.error('No error handler for loadBatches(…)'); // TODO
    }

    function onSave(batch){
        console.log('added',{batch});
        batches.push(batch);
        show_batch_form = false;
    }

    async function saveBatch(data){
		const resp = await post('batch', data.Batch);
		if (resp.ok) onSave(await resp.json());
    }

	function selectBatch(batch){
	    selected_batch = batch;
	}

    function showBatchForm(ev){
		show_batch_form = true;
	}

    onMount(loadBatches);
</script>

<section class="batches {selected_batch?'slim':''}">
    <h1>Batches</h1>
    {#if user.is_admin}
    {#if show_batch_form}
    <Overlay {overlayClosed}>
        <AutoForm model_names="Batch" button="Create new batch" onSave={saveBatch} title="New Batch"/>
    </Overlay>
    {:else}
    <button onclick={showBatchForm}>Add Batch</button>
    {/if}
    {/if}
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
        {#each batches as batch(batch.id)}
            <tr onclick={ev => selectBatch(batch)} class={selected_batch && batch.id == selected_batch.id?'selected':''}>
                <td>{batch.id}</td>
                <td>{batch.virus}</td>
                <td>
                    <UserDisplay id={batch.responsible_person} />
                </td>
                <td>{batch.creation_time.replace('T', ' ')}</td>
            </tr>
        {/each}
        </tbody>
    </table>
</section>

{#if selected_batch}
<BatchDisplay batch={selected_batch} />
{/if}

<!-- <pre style="text-align: left">new batch:<code>{JSON.stringify(new_batch,null,2)}</code></pre><!-- -->
