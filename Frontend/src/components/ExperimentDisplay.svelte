<script>
	import BatchDisplay      from './BatchDisplay.svelte';
	import Experiments       from './Experiments.svelte';
	import ExperimentDisplay from './ExperimentDisplay.svelte';
	import Overlay           from './Overlay.svelte';
	import Sequences         from './Sequences.svelte';
	import Sequencing        from './Sequencing.svelte';
	import SequencingForm    from './SequencingForm.svelte';
	import UserDisplay       from './UserDisplay.svelte';

	let { experiment } = $props();
    let overlay = $state(null);

    function addSeq(ev){
        overlay = 'sequence';
    }

    function overlayClosed(ev){
        overlay = null;
    }

    function sequenceSaved(sequence){
        overlay = null;
    }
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
                <th>Description</th>
                <td>{experiment.description}</td>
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

    <button onclick={addSeq} >Add Sequencing data</button>

    {#if overlay}
    <Overlay {overlayClosed}>
        <SequencingForm {experiment} onSave={sequenceSaved} />
    </Overlay>
    {/if}
</section>
