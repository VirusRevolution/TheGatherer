<script>
    import { get, post }  from '../lib/api.svelte';

    import AutoForm       from './AutoForm.svelte';
    import Overlay        from './Overlay.svelte';
    import UserDisplay    from './UserDisplay.svelte';

    let { aliquot, selected = $bindable() } = $props();
    let experiments = $state([]);
    let form = $state(false);
    const template = {
        Experiment: {
            id : 0,
            batch: aliquot.batch,
            aliquots : [ aliquot.id ]
        }
    }

    function addExperiment() {
        form = true;
    }

    function addSequencing(ev) {
        form = 'seq';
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

    async function saveExperiment(data){
        const resp = await post(`batch/${aliquot.batch}/experiments`,data.experiment);
        if (resp.ok) onSave(await resp.json());
        // TODO
    }

    async function saveSequencingExperiment(data){
        const resp = await post('sequencing', data);
        if (resp.ok) onSave(await resp.json());
    }

	function selectExperiment(experiment){
	    selected = experiment;
    }

    $effect(load);
</script>

<h2>Experiments</h2>
<button onclick={addExperiment}>Add Experiment</button>
<button onclick={addSequencing}>Add Sequencing Experiment</button>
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

{#if form == 'seq'}
<Overlay {overlayClosed}>
    <AutoForm button="Create experiment" model_names={['Experiment', 'SamplePreparation', 'SequencingStrategy']} onSave={saveSequencingExperiment} {template} />
</Overlay>
{:else if form}
<Overlay {overlayClosed}>
    <AutoForm button="Create new experiment" model_names="Experiment" onSave={saveExperiment} {template} title="New Experiment" />
</Overlay>
{/if}
