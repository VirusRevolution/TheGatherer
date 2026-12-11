<script>
    import { get } from '../lib/api.svelte';

    import Overlay from './Overlay.svelte';
    import ExperimentForm from './ExperimentForm.svelte';
    import UserDisplay from './UserDisplay.svelte';

    let { aliquot, selected = $bindable() } = $props();
    let experiments = $state([]);
    let form = $state(false);

    function addExperiment() {
        form = true;
    }

    async function load(){
    	const resp = await get(`batch/${aliquot.batch}/aliquot/${aliquot.id}/experiments`);
    	if (resp.ok) experiments = await resp.json();
    	// TODO: error handling
    }

    function onSave(experiment){
        experiments.push(experiment);
        form = false;
    }

    function overlayClosed(ev) {
        form = false;
    }

	function selectExperiment(experiment){
	    selected = experiment;
    }

    $effect(load);
</script>

<h2>Experiments</h2>
<button onclick={addExperiment}>Add Experiment</button>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Title</th>
            <th>Batch</th>
            <th>Aliquot</th>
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
        <td>{ex.aliquots}</td>
        <td><UserDisplay id={ex.responsible_person} /></td>
        <td>{ex.date.replace('T',' ')}</td>
        </tr>
        {/each}
    </tbody>
</table>

{#if form}
<Overlay {overlayClosed}>
    <ExperimentForm {aliquot} {onSave} />
</Overlay>
{/if}
