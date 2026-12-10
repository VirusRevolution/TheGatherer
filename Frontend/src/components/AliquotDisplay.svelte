<script>
	import BatchDisplay   from './BatchDisplay.svelte';
	import Experiments    from './Experiments.svelte';
	import Sequencing     from './Sequencing.svelte';
	import UserDisplay    from './UserDisplay.svelte';

	let { aliquot } = $props();
</script>

<section class="aliquot">
    <h1>Aliquot {aliquot.id}</h1>

    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{aliquot.id}</td>
            </tr>
            <tr>
                <th>Batch</th>
                <td>{aliquot.batch_id}</td>
            </tr>
            <tr>
                <th>Responsible person</th>
                <td>
                    <UserDisplay id={aliquot.responsible_person} />
                </td>
            </tr>
        </tbody>
    </table>

    <Experiments {aliquot} />

    <Sequencing {aliquot} />
</section>