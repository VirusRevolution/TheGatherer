<script>
    import Samples from './SampleList.svelte';
    let { sequencing, canEdit } = $props();
</script>

<style>
    .sequencing {
        display: block;
    }
    table {
        border-collapse: collapse;
        margin: 0 auto 1rem;
    }
    caption {
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: .5rem;
    }
    th, td {
        border: 1px solid #999;
        padding: .5rem 1rem;
        text-align: left;
    }
</style>

<section class="sequencing">
    <h1>Sequencing</h1>
    <table>
        <caption>Preparation</caption>
        <tbody>
            <tr>
                <th scope="row">Extraction Method</th>
                <td>{sequencing.preparation.extraction_method}</td>
            </tr>
            <tr>
                <th scope="row">Library Preparation</th>
                <td>{sequencing.preparation.library_preparation}</td>
            </tr>
        </tbody>
    </table>

    <table>
        <caption>Strategy</caption>
        <tbody>
            <tr>
                <th scope="row">Sequencer</th>
                <td>{sequencing.strategy.sequencer}</td>
            </tr>
            <tr>
                <th scope="row">R1</th>
                <td>{sequencing.strategy.r1}</td>
            </tr>
            <tr>
                <th scope="row">R2</th>
                <td>{sequencing.strategy.r2}</td>
            </tr>
            <tr>
                <th scope="row">I1</th>
                <td>{sequencing.strategy.i1}</td>
            </tr>
            <tr>
                <th scope="row">I2</th>
                <td>{sequencing.strategy.i2}</td>
            </tr>
            <tr>
                <th scope="row">Notes</th>
                <td>{sequencing.strategy.notes}</td>
            </tr>
        </tbody>
    </table>

    <Samples {sequencing} {canEdit} />
</section>

