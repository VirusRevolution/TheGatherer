<script>
	import BatchDisplay      from './BatchDisplay.svelte';
	import Experiments       from './Experiments.svelte';
	import ExperimentDisplay from './ExperimentDisplay.svelte';
	import Overlay           from './Overlay.svelte';
	import Sequences         from './Sequences.svelte';
	import SequencingDisplay from './SequencingDisplay.svelte';
	import SequencingForm    from './SequencingForm.svelte';
	import UserDisplay       from './UserDisplay.svelte';

	let { experiment } = $props();
    let overlay = $state(null);
    let detail = $state({
        type : null,
        data : null
    });

    function addSeq(ev){
        overlay = 'sequence';
    }

    function displaySequencing(sequencing){
        detail.type = 'seq';
        detail.data = sequencing;
    }

    function overlayClosed(ev){
        overlay = null;
    }

    function sequenceSaved(sequence){
        overlay = null;
    }

    function resetOnExperimentChange(){
		if (experiment) detail.type = null;
    }

	$effect(resetOnExperimentChange);
</script>

<section class="experiment">
    <h1>Experiment {experiment.id}</h1>

    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{experiment.id}</td>
            </tr>
            <tr>
                <th>Batch</th>
                <td>{experiment.batch}</td>
            </tr>
            <tr>
                <th>Aliquot</th>
                <td>{experiment.aliquots}</td>
            </tr>
            <tr>
                <th>Title</th>
                <td>{experiment.title}</td>
            </tr>
            <tr>
                <th>Responsible person</th>
                <td>
                    <UserDisplay id={experiment.responsible_person} />
                </td>
            </tr>
            <tr>
                <th>Date</th>
                <td>{experiment.date.replace('T', ' ')}</td>
            </tr>
        </tbody>
    </table>
    <p>{experiment.description}</p>

    <button onclick={addSeq} >Add Sequencing data</button>

    {#if overlay}
    <Overlay {overlayClosed}>
        <SequencingForm {experiment} onSave={sequenceSaved} />
    </Overlay>
    {/if}

    <Sequences {experiment} {displaySequencing} />
</section>

{#if detail.type == 'seq'}
<SequencingDisplay sequencing={detail.data} />
{/if}