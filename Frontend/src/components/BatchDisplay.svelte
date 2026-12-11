<script>
	import Aliquots from './Aliquots.svelte';
	import AliquotDisplay from './AliquotDisplay.svelte';
	import UserDisplay from './UserDisplay.svelte';
	let { batch } = $props();
    let selected = $state(null);

    function resetOnBatchChange(){
		if (batch) selected = null;
    }

	$effect(resetOnBatchChange);
</script>

<section class="batch {selected?'slim':''}">
    <h1>Batch {batch.id}</h1>
    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{batch.id}</td>
            </tr>
            <tr>
                <th>Virus</th>
                <td>{batch.virus}</td>
            </tr>
            <tr>
                <th>Responsible person</th>
                <td>
                    <UserDisplay id={batch.responsible_person} />
                </td>
            </tr>
        </tbody>
    </table>

    <Aliquots {batch} bind:selected />
</section>

{#if selected}
<AliquotDisplay aliquot={selected} />
{/if}