<script>
    import { get } from '../lib/api.svelte';

    import Overlay from './Overlay.svelte';
    import ExperimentForm from './ExperimentForm.svelte';
    import UserDisplay from './UserDisplay.svelte';

    let { batch_id, selected = $bindable(), editing = $bindable(false) } = $props();
    let experiments = $state([]);
    let form = $state(false);

    function addExperiment() {
        form = true;
    }

    async function load(){
    	const resp = await get(`batch/${encodeURIComponent(batch_id)}/experiments`);
    	if (resp.ok) experiments = await resp.json();
    	// TODO: error handling
    }

    function onSave(experiment){
        if (editing) Object.assign(selected, experiment);
        else experiments.push(experiment);
        overlayClosed();
    }

    function overlayClosed() {
        form = false;
        editing = false;
    }

	function selectExperiment(experiment){
	    selected = experiment;
    }

    $effect(load);
</script>

<h2>Techniques</h2>
<button onclick={addExperiment}>Add Technique</button>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Title</th>
            <th>Experiment</th>
            <th>Responsible Person</th>
            <th>Date</th>
        </tr>
    </thead>
    <tbody>
        {#each experiments as ex (ex.id)}
        <tr onclick={ev => selectExperiment(ex)} class={selected && selected.id == ex.id?'selected':''}>
            <td>{ex.id}</td>
        <td>{ex.title}</td>
        <td>{ex.batch}</td>
        <td><UserDisplay id={ex.responsible_person} /></td>
        <td>{ex.date.replace('T',' ')}</td>
        </tr>
        {/each}
    </tbody>
</table>

{#if form || (editing && selected)}
<Overlay {overlayClosed} fixed={editing}>
    <ExperimentForm {batch_id} technique={editing ? selected : null} {onSave} />
</Overlay>
{/if}
