<script>
    import Samples from './SampleList.svelte';
    import { setup_fields } from './fields.svelte';
    let { npt, canEdit } = $props();

    const tableFields = setup_fields.filter(field => field !== 'description' && field !== 'notes');
    const pairs = [];

    for (let i = 0; i < tableFields.length; i += 2) {
        pairs.push(tableFields.slice(i, i + 2));
    }
</script>

<style>
    .sequencing {
        display: block;
    }
    table {
        border-collapse: collapse;
        margin: 0 auto 1rem;
    }
    th, td {
        border: 1px solid #999;
        padding: .5rem 1rem;
    }
    tbody th, td {
        text-align: left;
    }
</style>

<section class="sequencing">
    <h1>Nanoparticle Tracking</h1>
    <table>
        <thead>
            <tr>
                <th colspan="4">Experiment Setup</th>
            </tr>
        </thead>
        <tbody>
        {#if npt.description}
            <tr>
                <th scope="row">Description</th>
                <td colspan="3">{npt.description}</td>
            </tr>
        {/if}
        {#each pairs as pair, i (i)}
            <tr>
                {#each pair as field (field)}
                    <th>{field.replace('_', ' ')}</th>
                    <td>{npt[field]}</td>
                {/each}
            </tr>
        {/each}
        {#if npt.notes}
            <tr>
                <th scope="row">Notes</th>
                <td colspan="3">{npt.notes}</td>
            </tr>
        {/if}
        </tbody>
    </table>

    <Samples {npt} {canEdit} />
</section>

